from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import streamlit as st

from vbconnection_rag.config import Settings
from vbconnection_rag.models import QueryFilters, UserContext
from vbconnection_rag.service import KnowledgeService

st.set_page_config(page_title="VBConnection Knowledge", layout="wide")


@st.cache_resource
def load_service() -> KnowledgeService:
    settings = Settings.from_env(ROOT)
    service = KnowledgeService(settings)
    service.ingest_path(settings.corpus_path)
    return service


service = load_service()
user = UserContext(role="reader", clearance=["public", "internal"], subject="streamlit-local")

st.title("VBConnection Knowledge")
st.caption("Consulta fundamentada no corpus versionado. Respostas sem evidência são recusadas.")

if "history" not in st.session_state:
    st.session_state.history = []
if "feedback" not in st.session_state:
    st.session_state.feedback = []

with st.sidebar:
    st.header("Filtros")
    module = st.text_input("Módulo", value="")
    uf = st.text_input("UF", value="")
    document_type = st.selectbox(
        "Tipo de documento",
        ["", "business_rule", "api_contract", "test_artifact", "architecture", "governance", "index"],
    )
    validation_status = st.selectbox(
        "Status de validação",
        ["", "not_validated", "partially_validated", "validated", "divergent", "blocked"],
    )
    st.caption(f"Gerador: {service.generator.name}")
    st.caption(f"Documentos: {len(service.documents)} · chunks: {service.store.count()}")

question = st.text_input(
    "Pergunta",
    placeholder="Qual campo é obrigatório no registro de contrato sintético da UF-EXEMPLO?",
)
ask = st.button("Consultar", type="primary")

if ask and question.strip():
    filters = QueryFilters(
        module=module or None,
        uf=uf or None,
        document_type=document_type or None,
        validation_status=validation_status or None,
    )
    answer = service.query(question.strip(), user, filters)
    st.session_state.history.append(answer)

for index, answer in enumerate(reversed(st.session_state.history)):
    st.subheader(answer.query)
    if answer.insufficient_evidence:
        st.warning(answer.answer)
    else:
        st.write(answer.answer)
    if answer.divergences:
        st.error("\n".join(answer.divergences))
    for limitation in answer.limitations:
        st.info(limitation)
    st.markdown("**Fontes**")
    for citation in answer.citations:
        st.markdown(
            f"- `{citation.document_id}` · {citation.title} · {citation.section} · "
            f"validação `{citation.validation_status}` · "
            f"[wiki]({citation.wiki_url})"
        )
        st.caption(citation.excerpt)
    choice = st.radio(
        "Esta resposta foi útil?",
        ["sem avaliação", "útil", "insuficiente"],
        key=f"feedback-{index}-{answer.query}",
        horizontal=True,
    )
    if choice != "sem avaliação":
        st.session_state.feedback.append({"query": answer.query, "choice": choice})

if st.session_state.feedback:
    st.caption(f"Avaliações nesta sessão: {len(st.session_state.feedback)}. Nada é enviado para fora.")
