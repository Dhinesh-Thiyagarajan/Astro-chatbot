"""
RAG vector store using ChromaDB + sentence-transformers.
Builds an in-memory collection from the curated knowledge base on first use.
"""
from __future__ import annotations

import logging
from functools import lru_cache
from typing import List, Dict, Any

import chromadb
from chromadb.utils import embedding_functions

from .knowledge_base import ASTROLOGY_NOTES

logger = logging.getLogger(__name__)

COLLECTION_NAME = "astrology_knowledge"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"  # Fast, good quality, ~80MB


@lru_cache(maxsize=1)
def _get_collection() -> chromadb.Collection:
    """Build and cache the ChromaDB collection (lazy, built once per process)."""
    logger.info("Initializing RAG vector store with %d documents...", len(ASTROLOGY_NOTES))

    client = chromadb.Client()  # In-memory; no persistence needed for this use case
    ef = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name=EMBEDDING_MODEL
    )

    # Delete existing collection if it exists (handles re-init)
    try:
        client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass

    collection = client.create_collection(
        name=COLLECTION_NAME,
        embedding_function=ef,
        metadata={"hnsw:space": "cosine"},
    )

    # Index all documents
    collection.add(
        ids=[note["id"] for note in ASTROLOGY_NOTES],
        documents=[note["content"] for note in ASTROLOGY_NOTES],
        metadatas=[
            {"title": note["title"], "category": note["category"]}
            for note in ASTROLOGY_NOTES
        ],
    )

    logger.info("RAG vector store ready.")
    return collection


def search_knowledge(query: str, n_results: int = 4) -> List[Dict[str, Any]]:
    """
    Search the astrology knowledge base for relevant passages.

    Args:
        query: Natural language query.
        n_results: Number of results to return.

    Returns:
        List of dicts with keys: title, category, content, distance
    """
    collection = _get_collection()
    results = collection.query(
        query_texts=[query],
        n_results=min(n_results, len(ASTROLOGY_NOTES)),
        include=["documents", "metadatas", "distances"],
    )

    output = []
    for doc, meta, dist in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0],
    ):
        output.append({
            "title": meta["title"],
            "category": meta["category"],
            "content": doc,
            "relevance_score": round(1 - dist, 4),  # Convert cosine distance to similarity
        })

    return output
