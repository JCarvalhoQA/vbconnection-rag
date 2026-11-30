from __future__ import annotations

import secrets
from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from vbconnection_rag import __version__
from vbconnection_rag.config import Settings
from vbconnection_rag.models import QueryFilters, UserContext
from vbconnection_rag.observability.metrics import public_metrics
from vbconnection_rag.service import KnowledgeService


class QueryRequest(BaseModel):
    query: str = Field(min_length=3, max_length=2000)
    module: str | None = None
    uf: str | None = None
    environment: str | None = None
    document_status: str | None = None
    validation_status: str | None = None
    document_type: str | None = None
    top_k: int = Field(default=5, ge=1, le=20)


class IngestRequest(BaseModel):
    path: str = Field(default="docs", min_length=1, max_length=200)


def authenticate(settings: Settings, api_key: str | None) -> UserContext:
    if api_key and settings.admin_api_key and secrets.compare_digest(api_key, settings.admin_api_key):
        return UserContext(
            role="admin",
            clearance=["public", "internal", "confidential", "restricted"],
            subject="api-admin",
        )
    if api_key and settings.reader_api_key and secrets.compare_digest(api_key, settings.reader_api_key):
        return UserContext(
            role="reader",
            clearance=["public", "internal"],
            subject="api-reader",
        )
    raise HTTPException(status_code=401, detail="Não autorizado")


def create_app(
    settings: Settings | None = None,
    service: KnowledgeService | None = None,
) -> FastAPI:
    settings = settings or Settings.from_env()
    service = service or KnowledgeService(settings)
    if service.store.count() == 0 and settings.corpus_path.exists():
        service.ingest_path(settings.corpus_path)

    app = FastAPI(
        title="VBConnection Knowledge API",
        version=__version__,
        description="Consulta fundamentada no corpus Markdown autorizado.",
    )
    app.state.settings = settings
    app.state.service = service

    def current_user(
        x_api_key: Annotated[str | None, Header(alias="X-API-Key")] = None,
    ) -> UserContext:
        return authenticate(settings, x_api_key)

    def require_admin(user: UserContext = Depends(current_user)) -> UserContext:
        if user.role != "admin":
            raise HTTPException(status_code=403, detail="Permissão administrativa obrigatória")
        return user

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/ready")
    def ready() -> dict[str, str | bool]:
        store_ok = bool(service.store.health())
        return {
            "status": "ready" if store_ok else "degraded",
            "store": store_ok,
            "generator": service.generator.name,
        }

    @app.post("/v1/query")
    def ask(body: QueryRequest, user: UserContext = Depends(current_user)) -> dict:
        answer = service.query(body.query, user, _filters(body))
        return answer.model_dump()

    @app.post("/v1/search")
    def search(body: QueryRequest, user: UserContext = Depends(current_user)) -> dict:
        return {"hits": service.search(body.query, user, _filters(body))}

    @app.post("/v1/ingest")
    def ingest(body: IngestRequest, user: UserContext = Depends(require_admin)) -> dict:
        del user
        target = (settings.project_root / body.path).resolve()
        result = service.ingest_path(target)
        return result.model_dump()

    @app.get("/v1/documents")
    def documents(user: UserContext = Depends(current_user)) -> dict:
        return {"documents": service.list_documents(user)}

    @app.get("/v1/documents/{document_id}")
    def document(document_id: str, user: UserContext = Depends(current_user)) -> dict:
        found = service.document(document_id, user)
        if found is None:
            raise HTTPException(status_code=404, detail="Documento não encontrado")
        return found.metadata.model_dump()

    @app.get("/v1/index/status")
    def index_status(user: UserContext = Depends(current_user)) -> dict:
        del user
        return {
            "documents": len(service.documents),
            "chunks": service.store.count(),
            "embedding_model": service.embedder.model_name,
            "embedding_dimension": service.embedder.dimension,
            "generator": service.generator.name,
        }

    @app.get("/v1/metrics")
    def metrics(user: UserContext = Depends(require_admin)) -> dict:
        del user
        return public_metrics(service.metrics)

    @app.exception_handler(PermissionError)
    def permission_error(_, exc: PermissionError) -> JSONResponse:
        return JSONResponse(status_code=403, content={"detail": str(exc)})

    return app


def _filters(body: QueryRequest) -> QueryFilters:
    return QueryFilters(
        module=body.module,
        uf=body.uf,
        environment=body.environment,
        document_status=body.document_status,
        validation_status=body.validation_status,
        document_type=body.document_type,
        top_k=body.top_k,
    )


app = create_app()
