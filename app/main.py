"""
FastAPI application entry point for Predictive AgentMesh.
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.db.session import create_tables
from app.api.v1.agent_routes import router as agent_router
from app.api.v1.negotiation_routes import router as negotiation_router
from app.api.v1.simulation_routes import router as simulation_router
from app.utils.logger import get_logger

logger = get_logger("main")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup: create DB tables. Shutdown: nothing extra needed."""
    logger.info("🚀 AgentMesh starting up…")
    await create_tables()
    logger.info("✅ Database tables ready.")
    yield
    logger.info("🛑 AgentMesh shutting down.")


app = FastAPI(
    title="Predictive AgentMesh API",
    description=(
        "A proactive AI negotiation ecosystem. Each user has an AI agent that "
        "predicts conflicts, simulates outcomes, and negotiates proactively."
    ),
    version="0.1.0-mvp",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# ── CORS ──────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Tighten in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ───────────────────────────────────────────────────────────────────
API_PREFIX = "/api/v1"
app.include_router(agent_router, prefix=API_PREFIX)
app.include_router(negotiation_router, prefix=API_PREFIX)
app.include_router(simulation_router, prefix=API_PREFIX)


# ── Health check ──────────────────────────────────────────────────────────────
@app.get("/", tags=["Health"])
async def root():
    return {
        "service": settings.app_name,
        "version": "0.1.0-mvp",
        "status": "running",
        "docs": "/docs",
    }


@app.get("/health", tags=["Health"])
async def health():
    return {"status": "ok"}
