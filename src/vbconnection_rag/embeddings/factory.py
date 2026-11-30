from __future__ import annotations

from vbconnection_rag.embeddings.hashing import EmbeddingProvider, HashingEmbeddingProvider


class FastEmbedProvider:
    def __init__(self, model_name: str) -> None:
        try:
            from fastembed import TextEmbedding
        except ImportError as exc:
            raise RuntimeError(
                "O extra 'semantic' não está instalado. Use pip install -e .[semantic]."
            ) from exc
        self.model_name = model_name
        self._model = TextEmbedding(model_name=model_name)
        sample = list(self._model.embed(["dimensao"]))[0]
        self.dimension = len(list(sample))

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        return [list(map(float, vector)) for vector in self._model.embed(texts)]

    def embed_query(self, text: str) -> list[float]:
        return self.embed_documents([text])[0]


def build_embedding_provider(
    provider: str,
    *,
    dimension: int,
    model_name: str,
    fastembed_model: str,
) -> EmbeddingProvider:
    if provider == "hashing":
        return HashingEmbeddingProvider(dimension=dimension, model_name=model_name)
    if provider == "fastembed":
        return FastEmbedProvider(fastembed_model)
    raise ValueError(f"Provedor de embedding desconhecido: {provider}")
