"""FastAPI application entry point for AutoOrder."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import init_db, close_db
from routers import orders, dashboard


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize and tear down database on app start/stop."""
    await init_db()
    yield
    await close_db()


app = FastAPI(
    title="AutoOrder - AI Order Management Agent System",
    description="An intelligent order management system powered by LangGraph agents.",
    version="1.0.0",
    lifespan=lifespan,
)

# ── CORS ──────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ───────────────────────────────────
app.include_router(orders.router, prefix="/api", tags=["Orders"])
app.include_router(dashboard.router, prefix="/api", tags=["Dashboard"])


@app.get("/health")
async def health_check():
    return {"status": "ok", "service": "autoorder"}