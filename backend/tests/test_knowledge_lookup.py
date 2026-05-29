"""
Unit tests for knowledge_lookup RAG tool.
All tests run offline — no API key required.
"""
import pytest
from app.tools.knowledge_lookup import knowledge_lookup


class TestKnowledgeLookup:

    def test_basic_query_returns_results(self):
        result = knowledge_lookup.invoke({"query": "What does Saturn mean in astrology?"})
        assert "error" not in result
        assert result["result_count"] > 0
        assert len(result["results"]) > 0

    def test_result_structure(self):
        result = knowledge_lookup.invoke({"query": "Mercury retrograde"})
        assert "error" not in result
        for r in result["results"]:
            assert "title" in r
            assert "content" in r
            assert "category" in r
            assert "relevance_score" in r
            assert 0.0 <= r["relevance_score"] <= 1.0

    def test_career_query_returns_relevant_result(self):
        result = knowledge_lookup.invoke({"query": "career 10th house Midheaven"})
        assert "error" not in result
        titles = [r["title"] for r in result["results"]]
        contents = " ".join(r["content"] for r in result["results"])
        assert any("career" in t.lower() or "10th" in t for t in titles) or \
               "career" in contents.lower()

    def test_saturn_query_returns_saturn_content(self):
        result = knowledge_lookup.invoke({"query": "Saturn discipline karma responsibility"})
        assert "error" not in result
        contents = " ".join(r["content"] for r in result["results"])
        assert "Saturn" in contents

    def test_venus_relationships_query(self):
        result = knowledge_lookup.invoke({"query": "Venus love relationships partnerships"})
        assert "error" not in result
        contents = " ".join(r["content"] for r in result["results"])
        assert "Venus" in contents

    def test_returns_up_to_four_results(self):
        result = knowledge_lookup.invoke({"query": "planets signs houses aspects"})
        assert "error" not in result
        assert result["result_count"] <= 4

    def test_empty_query_returns_error(self):
        result = knowledge_lookup.invoke({"query": ""})
        assert "error" in result
        assert "empty" in result["error"].lower()

    def test_whitespace_query_returns_error(self):
        result = knowledge_lookup.invoke({"query": "   "})
        assert "error" in result

    def test_too_long_query_returns_error(self):
        result = knowledge_lookup.invoke({"query": "x" * 501})
        assert "error" in result
        assert "long" in result["error"].lower()

    def test_disclaimer_content_present(self):
        """The knowledge base must contain the safety disclaimer."""
        result = knowledge_lookup.invoke({"query": "astrology medical legal financial advice"})
        assert "error" not in result
        contents = " ".join(r["content"] for r in result["results"])
        assert any(word in contents.lower() for word in
                   ["guidance", "reflection", "not a substitute", "professional"])

    def test_query_field_echoed_back(self):
        q = "What is the North Node?"
        result = knowledge_lookup.invoke({"query": q})
        assert "error" not in result
        assert result["query"] == q
