"""AutoOrder — AI Order Management Agent System

FastAPI application entry point.
"""
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.routers.orders import router as orders_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: startup and shutdown events."""
    # Startup
    print("🚀 AutoOrder AI Agent System starting...")
    yield
    # Shutdown
    print("👋 AutoOrder shutting down.")


app = FastAPI(
    title="AutoOrder — AI Order Management Agent System",
    description="Multi-agent order processing pipeline powered by LangGraph",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API Routes
app.include_router(orders_router)


@app.get("/")
async def root():
    return {
        "service": "AutoOrder AI Agent System",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
    }


@app.get("/health")
async def health():
    return {"status": "healthy", "service": "autoorder"}