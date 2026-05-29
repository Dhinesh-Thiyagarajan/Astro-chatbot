"""
AstroAgent FastAPI application entry point.
"""
from __future__ import annotations

import logging
import sys

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.api.routes import router

# ── Logging ────────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    stream=sys.stdout,
)
logger = logging.getLogger(__name__)

# ── App ────────────────────────────────────────────────────────────────────────
app = FastAPI(
    title="AstroAgent — Aradhana",
    description="An agentic AI astrologer powered by LangGraph and real ephemeris data.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.get("/health")
async def health():
    return {"status": "ok", "model": settings.openai_model}


@app.on_event("startup")
async def startup_event():
    logger.info("AstroAgent starting up...")
    # Pre-warm the RAG vector store so first request isn't slow
    try:
        from app.rag.vector_store import _get_collection
        _get_collection()
        logger.info("RAG vector store initialized.")
    except Exception as e:
        logger.warning("RAG pre-warm failed (will retry on first use): %s", e)
    # Pre-compile the graph
    try:
        from app.graph.builder import get_graph
        get_graph()
        logger.info("LangGraph compiled.")
    except Exception as e:
        logger.warning("Graph pre-compile failed: %s", e)
