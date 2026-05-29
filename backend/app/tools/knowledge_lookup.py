"""
Tool: knowledge_lookup
RAG-based lookup over the curated astrology knowledge base.
Keeps interpretations grounded and consistent.
"""
from __future__ import annotations

import logging
from langchain_core.tools import tool

logger = logging.getLogger(__name__)


@tool
def knowledge_lookup(query: str) -> dict:
    """
    Search the curated astrology knowledge base for relevant information.

    Use this tool to ground interpretations in consistent reference material
    about planets, signs, houses, aspects, and special topics.

    Args:
        query: A natural language question or topic, e.g.
               "What does Saturn in the 10th house mean for career?"
               "Explain Mercury retrograde"
               "What is the significance of the 7th house?"

    Returns:
        dict with key: results (list of relevant passages with title and content)
        or an error dict with key: error
    """
    if not query or not query.strip():
        return {"error": "Query cannot be empty."}

    query = query.strip()
    if len(query) > 500:
        return {"error": "Query is too long (max 500 characters)."}

    try:
        from app.rag.vector_store import search_knowledge
        results = search_knowledge(query, n_results=4)
        return {
            "query": query,
            "results": results,
            "result_count": len(results),
        }
    except Exception as e:
        logger.error("Knowledge lookup error: %s", e)
        return {"error": f"Knowledge lookup failed: {e}"}
