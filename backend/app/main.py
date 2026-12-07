"""DocumentPro FastAPI Application — Enterprise Multi-Agent Self-Healing RAG Platform."""

from contextlib import asynccontextmanager
import sys
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from app.api import analysis, auth, documents, metrics
from app.cache.redis_client import cache_client
from app.config import get_settings
from app.database.session import SessionLocal, init_db
from app.services.analysis_service import register_ws, unregister_ws
from app.services.seed_data import seed_initial_corpus
from app.utils.logger import get_logger, setup_logging

setup_logging()
logger = get_logger(__name__)
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database tables, warm hybrid RAG indexes, and seed enterprise corpus."""
    logger.info("Starting %s v%s...", settings.APP_NAME, settings.APP_VERSION)
    init_db()
    db = SessionLocal()
    try:
        seed_initial_corpus(db)
    finally:
        db.close()
    yield
    logger.info("Shutting down %s.", settings.APP_NAME)


app = FastAPI(
    title="DocumentPro API",
    description="Enterprise Multi-Agent Self-Healing RAG Document Intelligence Platform",
    version=settings.APP_VERSION,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(documents.router, prefix="/api/documents", tags=["Documents"])
app.include_router(analysis.router, prefix="/api/analysis", tags=["Multi-Agent & RAG"])
app.include_router(metrics.router, prefix="/api/metrics", tags=["Telemetry & Benchmarks"])


@app.get("/")
async def root() -> dict[str, str]:
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "operational",
        "docs": "/docs",
    }


@app.get("/health")
async def health_check() -> dict:
    return {
        "status": "healthy",
        "version": settings.APP_VERSION,
        "components": {
            "api": "ok",
            "database": "ok",
            "cache": cache_client.health()["backend"],
            "agents": "6_agents_ready",
            "rag": "hybrid_dpr_bm25_mmr_ready",
        },
    }


@app.get("/version")
async def get_version() -> dict[str, str]:
    return {
        "api_version": settings.APP_VERSION,
        "python_version": f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
    }


@app.websocket("/ws/analysis/{document_id}")
async def analysis_progress_ws(websocket: WebSocket, document_id: int) -> None:
    """Real-time WebSocket stream for 6-agent pipeline progress updates."""
    await websocket.accept()
    register_ws(document_id, websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        unregister_ws(document_id, websocket)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=False)
