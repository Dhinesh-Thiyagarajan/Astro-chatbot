"""
Ollama-based LLM factory — drop-in replacement for the Gemini/OpenAI factory.
Uses langchain-ollama which talks to the local Ollama server at http://localhost:11434.
"""
from langchain_ollama import ChatOllama

from app.config import settings


def make_llm(tools=None):
    """Build a local Ollama LLM with optional tool binding."""
    llm = ChatOllama(
        model=settings.ollama_model,
        base_url=settings.ollama_base_url,
        temperature=0.7,
        # num_ctx controls context window — 8192 is enough for our prompts
        num_ctx=8192,
    )
    if tools:
        return llm.bind_tools(tools)
    return llm
