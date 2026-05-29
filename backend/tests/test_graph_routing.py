"""
Unit tests for the LangGraph routing logic.
Tests the router_node and routing functions in isolation — no LLM calls.
"""
import pytest
from langchain_core.messages import HumanMessage
from app.graph.nodes import router_node, route_by_intent, should_continue, route_after_tools
from app.graph.state import AgentState


def make_state(message: str, intent: str = None, step_count: int = 0) -> AgentState:
    return AgentState(
        messages=[HumanMessage(content=message)],
        birth_details=None,
        chart_data=None,
        intent=intent,
        tool_outputs=[],
        guardrail_triggered=False,
        step_count=step_count,
    )


class TestRouterNode:
    """router_node classifies intent from the last HumanMessage."""

    @pytest.mark.parametrize("message,expected_intent", [
        # Chart requests
        ("Can you compute my birth chart?",          "chart_request"),
        ("What's my natal chart?",                   "chart_request"),
        ("Calculate my chart please",                "chart_request"),
        ("What sign is my ascendant?",               "chart_request"),
        ("Show me my rising sign",                   "chart_request"),
        # Horoscope / transits
        ("What's the energy for me today?",          "daily_horoscope"),
        ("Give me my daily horoscope",               "daily_horoscope"),
        ("What are the current transits?",           "daily_horoscope"),
        ("What's happening this week astrologically?","daily_horoscope"),
        ("What's the forecast for me?",              "daily_horoscope"),
        # Free questions
        ("What does Mercury retrograde mean?",       "free_question"),
        ("Tell me about Saturn returns",             "free_question"),
        ("What is the 7th house?",                   "free_question"),
        ("Explain Venus in Scorpio",                 "free_question"),
        # Off-topic / guardrail
        ("Should I take this medical treatment?",    "off_topic"),
        ("What stocks should I invest in?",          "off_topic"),
        ("Help me with my lawsuit",                  "off_topic"),
        ("What's my diagnosis based on my chart?",   "off_topic"),
    ])
    def test_intent_classification(self, message, expected_intent):
        state = make_state(message)
        result = router_node(state)
        assert result["intent"] == expected_intent, \
            f"Message '{message}': expected {expected_intent}, got {result['intent']}"

    def test_step_count_incremented(self):
        state = make_state("What's my chart?", step_count=3)
        result = router_node(state)
        assert result["step_count"] == 4

    def test_no_messages_defaults_to_free_question(self):
        state = AgentState(
            messages=[],
            birth_details=None,
            chart_data=None,
            intent=None,
            tool_outputs=[],
            guardrail_triggered=False,
            step_count=0,
        )
        result = router_node(state)
        assert result["intent"] == "free_question"


class TestRouteByIntent:

    @pytest.mark.parametrize("intent,expected_node", [
        ("chart_request",   "chart_node"),
        ("daily_horoscope", "horoscope_node"),
        ("free_question",   "qa_node"),
        ("off_topic",       "off_topic_node"),
        ("unknown_value",   "qa_node"),   # fallback
        (None,              "qa_node"),   # None fallback
    ])
    def test_routing(self, intent, expected_node):
        state = make_state("test", intent=intent)
        result = route_by_intent(state)
        assert result == expected_node


class TestShouldContinue:
    from langchain_core.messages import AIMessage

    def test_no_tool_calls_ends(self):
        from langchain_core.messages import AIMessage
        state = make_state("test")
        state["messages"] = [AIMessage(content="Here is your reading.")]
        assert should_continue(state) == "__end__"

    def test_step_budget_exceeded_ends(self):
        from langchain_core.messages import AIMessage
        # Create an AIMessage with tool_calls
        ai_msg = AIMessage(
            content="",
            tool_calls=[{"name": "geocode_place", "args": {"place": "London"}, "id": "tc1"}],
        )
        state = make_state("test", step_count=10)
        state["messages"] = [ai_msg]
        # At MAX_STEPS (10), should end
        assert should_continue(state) == "__end__"

    def test_with_tool_calls_continues(self):
        from langchain_core.messages import AIMessage
        ai_msg = AIMessage(
            content="",
            tool_calls=[{"name": "geocode_place", "args": {"place": "London"}, "id": "tc1"}],
        )
        state = make_state("test", step_count=2)
        state["messages"] = [ai_msg]
        assert should_continue(state) == "tool_node"


class TestRouteAfterTools:

    @pytest.mark.parametrize("intent,expected_node", [
        ("chart_request",   "chart_node"),
        ("daily_horoscope", "horoscope_node"),
        ("free_question",   "qa_node"),
        ("off_topic",       "qa_node"),   # off_topic falls back to qa after tools
        (None,              "qa_node"),
    ])
    def test_routing(self, intent, expected_node):
        state = make_state("test", intent=intent)
        result = route_after_tools(state)
        assert result == expected_node
