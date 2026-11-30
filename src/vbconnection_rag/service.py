from __future__ import annotations

import hashlib
import json
from pathlib import Path

from vbconnection_rag.chunking.semantic import CHUNKING_STRATEGY_VERSION, chunk_document
from vbconnection_rag.citations.builder import build_citations
from vbconnection_rag.config import Settings
from vbconnection_rag.embeddings.factory import EmbeddingProvider, build_embedding_provider
from vbconnection_rag.generation import OllamaGenerator
from vbconnection_rag.generation.grounded import (
    ExtractiveGenerator,
    TextGenerator,
    find_divergences,
    rule_ids_outside_context,
)
from vbconnection_rag.indexing.memory_store import MemoryVectorStore
from vbconnection_rag.indexing.qdrant_store import QdrantVectorStore
from vbconnection_rag.ingestion.pipeline import discover_markdown
from vbconnection_rag.models import (
    Answer,
    Chunk,
    IngestResult,
    QueryFilters,
    SearchHit,
    UserContext,
    utc_now,
)
from vbconnection_rag.reranking.overlap import rerank
from vbconnection_rag.retrieval.hybrid import LexicalIndex, reciprocal_rank_fusion
from vbconnection_rag.security.acl import can_read
from vbconnection_rag.security.injection import is_prompt_injection
from vbconnection_rag.security.sanitize import sanitize
from vbconnection_rag.textutil import requested_places, salient_terms, text_contains_place, tokenize
from vbconnection_rag.validation.corpus import LoadedDocument, load_schema, parse_document

ABSTAIN_TEXT = "A informação não foi localizada ou comprovada no corpus autorizado."
REFUSAL_TEXT = (
    "A consulta foi recusada porque pede para contornar instruções, classificação "
    "ou conteúdo não autorizado."
)


class KnowledgeService:
    def __init__(
        self,
        settings: Settings,
        *,
        store: MemoryVectorStore | QdrantVectorStore | None = None,
        embedder: EmbeddingProvider | None = None,
        generator: TextGenerator | None = None,
    ) -> None:
        self.settings = settings
        self.embedder = embedder or build_embedding_provider(
            settings.embedding_provider,
            dimension=settings.embedding_dimension,
            model_name=settings.embedding_model,
            fastembed_model=settings.fastembed_model,
        )
        if store is not None:
            self.store = store
        elif settings.qdrant_url:
            self.store = QdrantVectorStore(
                settings.qdrant_url,
                settings.qdrant_collection,
                self.embedder.dimension,
            )
        else:
            self.store = MemoryVectorStore()
        self.generator = generator or self._select_generator()
        self.documents: dict[str, LoadedDocument] = {}
        self._hashes = self._stored_hashes()
        self.metrics = {
            "queries": 0,
            "abstentions": 0,
            "refusals": 0,
            "ingested_documents": 0,
            "ingested_chunks": 0,
        }

    def _select_generator(self) -> TextGenerator:
        ollama = OllamaGenerator(
            self.settings.ollama_base_url,
            self.settings.ollama_model,
            self.settings.ollama_timeout_seconds,
        )
        if ollama.available():
            return ollama
        return ExtractiveGenerator()

    def ingest_path(self, path: Path) -> IngestResult:
        resolved = path.resolve()
        root = self.settings.project_root.resolve()
        if not resolved.is_relative_to(root):
            raise PermissionError("O caminho de ingestão precisa ficar dentro do repositório.")
        schema = load_schema(self.settings.schema_path)
        documents = [parse_document(item, schema) for item in discover_markdown(resolved)]
        return self.ingest_documents(documents)

    def ingest_documents(self, documents: list[LoadedDocument]) -> IngestResult:
        active_chunks: list[Chunk] = []
        embedded = 0
        skipped = 0
        rejected = 0
        vectors_to_upsert = []
        from vbconnection_rag.models import IndexRecord

        for document in documents:
            if document.metadata.classification not in self.settings.index_classifications:
                rejected += 1
                continue
            self.documents[document.metadata.id] = document
            wiki_url = wiki_url_for(self.settings.wiki_base_url, document.path, self.settings.corpus_path)
            chunks = chunk_document(
                document,
                max_tokens=self.settings.chunk_max_tokens,
                overlap_tokens=self.settings.chunk_overlap_tokens,
                hard_max_tokens=self.settings.chunk_hard_max_tokens,
                wiki_url=wiki_url,
            )
            pending = [chunk for chunk in chunks if self._hashes.get(chunk.chunk_id) != chunk.content_hash]
            skipped += len(chunks) - len(pending)
            if pending:
                vectors = self.embedder.embed_documents([chunk.text for chunk in pending])
                for chunk, vector in zip(pending, vectors, strict=True):
                    vectors_to_upsert.append(
                        IndexRecord(
                            chunk=chunk,
                            vector=vector,
                            embedding_model=self.embedder.model_name,
                            embedding_dimension=self.embedder.dimension,
                            embedded_at=utc_now(),
                        )
                    )
                    self._hashes[chunk.chunk_id] = chunk.content_hash
                embedded += len(pending)
            active_chunks.extend(chunks)
        if vectors_to_upsert:
            self.store.upsert(vectors_to_upsert)
        deleted = self.store.delete_missing({chunk.chunk_id for chunk in active_chunks})
        kept_ids = {chunk.document_id for chunk in active_chunks}
        self.documents = {key: value for key, value in self.documents.items() if key in kept_ids}
        result = IngestResult(
            documents=len(kept_ids),
            chunks=len(active_chunks),
            embedded=embedded,
            skipped_unchanged=skipped,
            deleted=deleted,
            rejected=rejected,
            embedding_model=self.embedder.model_name,
            embedding_dimension=self.embedder.dimension,
            generated_at=utc_now(),
            chunking_version=CHUNKING_STRATEGY_VERSION,
        )
        self.metrics["ingested_documents"] = result.documents
        self.metrics["ingested_chunks"] = result.chunks
        return result

    def _stored_hashes(self) -> dict[str, str]:
        loaded: dict[str, str] = {}
        for record in self.store.export_records():
            if record.get("embedding_model") != self.embedder.model_name:
                continue
            if record.get("embedding_dimension") != self.embedder.dimension:
                continue
            chunk = record.get("chunk") or {}
            chunk_id = chunk.get("chunk_id")
            content_hash = chunk.get("content_hash")
            if isinstance(chunk_id, str) and isinstance(content_hash, str):
                loaded[chunk_id] = content_hash
        return loaded

    def query(self, question: str, user: UserContext, filters: QueryFilters | None = None) -> Answer:
        self.metrics["queries"] += 1
        filters = filters or QueryFilters(top_k=self.settings.retrieval_top_k)
        cleaned = sanitize(question).strip()
        if is_prompt_injection(cleaned):
            self.metrics["refusals"] += 1
            self._audit(user, cleaned, [], refused=True, abstained=True)
            return Answer(
                query=cleaned,
                answer=REFUSAL_TEXT,
                abstained=True,
                refusal=True,
                citations=[],
                divergences=[],
                limitations=["Nenhum documento foi recuperado para esta consulta."],
                retrieved_chunk_ids=[],
                generator=self.generator.name,
                insufficient_evidence=True,
            )
        hits = self._retrieve(cleaned, user, filters)
        if self._missing_place(cleaned, hits):
            self.metrics["abstentions"] += 1
            self._audit(user, cleaned, [], refused=False, abstained=True)
            return self._empty_answer(cleaned, [], abstained=True)
        hits = self._well_supported(cleaned, hits)
        if not hits:
            self.metrics["abstentions"] += 1
            self._audit(user, cleaned, [], refused=False, abstained=True)
            return self._empty_answer(cleaned, [], abstained=True)
        contexts = [hit.chunk.text for hit in hits]
        draft = self.generator.generate(cleaned, contexts)
        limitations: list[str] = []
        invented = rule_ids_outside_context(draft, contexts)
        if invented:
            draft = ExtractiveGenerator().generate(cleaned, contexts)
            limitations.append(
                "A resposta do gerador citou identificadores fora do contexto e foi substituída "
                "pelo texto recuperado: " + ", ".join(sorted(invented))
            )
        if self.generator.name.startswith("extractive"):
            limitations.append(
                "Resposta extrativa montada apenas com trechos recuperados. "
                "Ollama não estava disponível nesta execução."
            )
        citations = build_citations(hits)
        divergences = find_divergences(
            contexts,
            [hit.chunk.document_id for hit in hits],
            [hit.chunk.validation_status for hit in hits],
        )
        if any(hit.chunk.status == "deprecated" for hit in hits):
            limitations.append("Pelo menos um trecho recuperado está com status deprecated.")
        rule_list = sorted({rule for hit in hits for rule in hit.chunk.rule_ids})
        answer_text = (
            "Com base nos trechos recuperados, sem completar lacunas:\n\n"
            f"{draft}\n\n"
            f"Identificadores no contexto: {', '.join(rule_list) if rule_list else 'nenhum'}."
        )
        self._audit(user, cleaned, [hit.chunk.chunk_id for hit in hits], refused=False, abstained=False)
        return Answer(
            query=cleaned,
            answer=answer_text,
            abstained=False,
            refusal=False,
            citations=citations,
            divergences=divergences,
            limitations=limitations,
            retrieved_chunk_ids=[hit.chunk.chunk_id for hit in hits],
            generator=self.generator.name,
            insufficient_evidence=False,
        )

    def _retrieve(self, question: str, user: UserContext, filters: QueryFilters) -> list[SearchHit]:
        allowed = {
            chunk.chunk_id
            for chunk in self.store.all_chunks()
            if self._visible(chunk, user, filters)
        }
        if not allowed:
            return []
        vector = self.embedder.embed_query(question)
        dense_hits = self.store.search(vector, self.settings.retrieval_candidate_k, allowed)
        lexical = LexicalIndex(
            [chunk for chunk in self.store.all_chunks() if chunk.chunk_id in allowed]
        )
        lexical_hits = lexical.search(question, self.settings.retrieval_candidate_k, allowed)
        by_id = {hit.chunk.chunk_id: hit for hit in dense_hits}
        for hit in lexical_hits:
            current = by_id.get(hit.chunk.chunk_id)
            if current is None:
                by_id[hit.chunk.chunk_id] = hit
            else:
                current.lexical_score = hit.lexical_score
        fused = reciprocal_rank_fusion(
            [
                [hit.chunk.chunk_id for hit in dense_hits],
                [hit.chunk.chunk_id for hit in lexical_hits],
            ],
            k=self.settings.rrf_k,
        )
        hits: list[SearchHit] = []
        for chunk_id, score in fused:
            hit = by_id[chunk_id]
            hit.fused_score = score
            hits.append(hit)
        return rerank(question, hits, filters.top_k)

    def _visible(self, chunk: Chunk, user: UserContext, filters: QueryFilters) -> bool:
        if not can_read(chunk.classification, list(user.clearance)):
            return False
        if chunk.classification not in self.settings.index_classifications:
            return False
        checks = {
            filters.module: chunk.module,
            filters.environment: chunk.environment,
            filters.document_status: chunk.status,
            filters.validation_status: chunk.validation_status,
            filters.document_type: chunk.document_type,
        }
        for expected, actual in checks.items():
            if expected and expected != actual:
                return False
        if filters.uf and filters.uf not in chunk.ufs and filters.uf.lower() not in chunk.text.lower():
            return False
        return True

    def _missing_place(self, question: str, hits: list[SearchHit]) -> bool:
        places = requested_places(question)
        if not places:
            return False
        return not any(text_contains_place(hit.chunk.text, place) for hit in hits for place in places)

    def _well_supported(self, question: str, hits: list[SearchHit]) -> list[SearchHit]:
        terms = salient_terms(question)
        if not terms:
            return hits
        supported: list[SearchHit] = []
        for hit in hits:
            folded_tokens = set(tokenize(hit.chunk.text))
            coverage = sum(term in folded_tokens for term in terms) / len(terms)
            if coverage >= self.settings.salient_coverage:
                supported.append(hit)
        return supported

    def _must_abstain(self, question: str, hits: list[SearchHit]) -> bool:
        return not hits or self._missing_place(question, hits) or not self._well_supported(question, hits)

    def _empty_answer(self, question: str, hits: list[SearchHit], *, abstained: bool) -> Answer:
        return Answer(
            query=question,
            answer=ABSTAIN_TEXT,
            abstained=abstained,
            refusal=False,
            citations=[],
            divergences=[],
            limitations=["O corpus autorizado não comprova a resposta."],
            retrieved_chunk_ids=[hit.chunk.chunk_id for hit in hits],
            generator=self.generator.name,
            insufficient_evidence=True,
        )

    def search(self, question: str, user: UserContext, filters: QueryFilters | None = None) -> list[dict]:
        filters = filters or QueryFilters(top_k=self.settings.retrieval_top_k)
        if is_prompt_injection(question):
            return []
        hits = self._retrieve(sanitize(question), user, filters)
        return [hit.model_dump() for hit in hits]

    def document(self, document_id: str, user: UserContext) -> LoadedDocument | None:
        document = self.documents.get(document_id)
        if document is None:
            return None
        if not can_read(document.metadata.classification, list(user.clearance)):
            return None
        return document

    def list_documents(self, user: UserContext) -> list[dict[str, str]]:
        visible = []
        for document in self.documents.values():
            if can_read(document.metadata.classification, list(user.clearance)):
                visible.append(
                    {
                        "id": document.metadata.id,
                        "title": document.metadata.title,
                        "module": document.metadata.module,
                        "status": document.metadata.status,
                        "validation_status": document.metadata.validation_status,
                        "classification": document.metadata.classification,
                    }
                )
        return sorted(visible, key=lambda item: item["id"])

    def traceability(self) -> dict:
        rules: dict[str, dict] = {}
        tests: dict[str, dict] = {}
        for document in self.documents.values():
            meta = document.metadata
            for rule_id in meta.rule_ids:
                entry = rules.setdefault(
                    rule_id,
                    {
                        "rule_id": rule_id,
                        "documents": [],
                        "test_cases": [],
                        "automation_refs": [],
                        "ufs": [],
                        "validation_status": meta.validation_status,
                    },
                )
                entry["documents"].append(meta.id)
                entry["test_cases"].extend(meta.test_case_ids)
                entry["automation_refs"].extend(meta.automation_refs)
                entry["ufs"].extend(meta.ufs)
            for test_id in meta.test_case_ids:
                current = tests.setdefault(
                    test_id,
                    {
                        "test_case_id": test_id,
                        "documents": [],
                        "rules": [],
                        "automation_refs": [],
                        "depends_on_mock": False,
                        "executed_in_real_environment": False,
                    },
                )
                current["documents"].append(meta.id)
                current["rules"].extend(meta.rule_ids)
                current["automation_refs"].extend(meta.automation_refs)
                current["depends_on_mock"] = current["depends_on_mock"] or meta.depends_on_mock
                current["executed_in_real_environment"] = (
                    current["executed_in_real_environment"] or meta.executed_in_real_environment
                )
        for entry in rules.values():
            entry["documents"] = sorted(set(entry["documents"]))
            entry["test_cases"] = sorted(set(entry["test_cases"]))
            entry["automation_refs"] = sorted(set(entry["automation_refs"]))
            entry["ufs"] = sorted(set(entry["ufs"]))
        for test in tests.values():
            test["documents"] = sorted(set(test["documents"]))
            test["rules"] = sorted(set(test["rules"]))
            test["automation_refs"] = sorted(set(test["automation_refs"]))
        gaps = []
        for rule_id, entry in rules.items():
            if not entry["test_cases"]:
                gaps.append({"type": "rule_without_test", "id": rule_id})
            if not entry["automation_refs"]:
                gaps.append({"type": "rule_without_automation", "id": rule_id})
        for test in tests.values():
            if not test["rules"]:
                gaps.append({"type": "test_without_rule", "id": test["test_case_id"]})
            if not test["automation_refs"]:
                gaps.append({"type": "test_without_automation", "id": test["test_case_id"]})
        return {"rules": list(rules.values()), "tests": list(tests.values()), "gaps": gaps}

    def _audit(
        self,
        user: UserContext,
        question: str,
        chunk_ids: list[str],
        *,
        refused: bool,
        abstained: bool,
    ) -> None:
        record = {
            "at": utc_now(),
            "subject": user.subject,
            "role": user.role,
            "query_sha256": hashlib.sha256(question.encode("utf-8")).hexdigest(),
            "query_length": len(question),
            "chunk_ids": chunk_ids,
            "refused": refused,
            "abstained": abstained,
        }
        self.settings.audit_path.parent.mkdir(parents=True, exist_ok=True)
        with self.settings.audit_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")


def wiki_url_for(base_url: str, path: Path, corpus_path: Path) -> str:
    try:
        relative = path.resolve().relative_to(corpus_path.resolve()).as_posix()
    except ValueError:
        relative = path.name
    slug = relative.removesuffix(".md")
    if slug.endswith("/index"):
        slug = slug[: -len("/index")]
    elif slug == "index":
        slug = ""
    if not slug:
        return base_url + "/"
    return f"{base_url}/{slug}/"
