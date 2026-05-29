"""
LangGraph node implementations for the AstroAgent.

Graph topology:
  START → router → [chart_node | horoscope_node | qa_node]
        → tool_node (loops back to reasoning node)
        → response_node → END
"""
from __future__ import annotations

import json
import logging
from datetime import date
from typing import Any, Dict, Literal

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_openai import ChatOpenAI

from app.config import settings
from app.graph.state import AgentState
from app.tools.geocode import geocode_place
from app.tools.birth_chart import compute_birth_chart
from app.tools.transits import get_daily_transits
from app.tools.knowledge_lookup import knowledge_lookup

logger = logging.getLogger(__name__)

MAX_STEPS = 10  # Hard budget to prevent runaway loops

# ── Tool registry ─────────────────────────────────────────────────────────────
ALL_TOOLS = [geocode_place, compute_birth_chart, get_daily_transits, knowledge_lookup]
TOOLS_BY_NAME = {t.name: t for t in ALL_TOOLS}

# ── LLM instances ─────────────────────────────────────────────────────────────
def _make_llm(tools=None):
    llm = ChatOpenAI(
        model=settings.openai_model,
        api_key=settings.openai_api_key,
        temperature=0.7,
        streaming=True,
    )
    if tools:
        return llm.bind_tools(tools)
    return llm


# ── System prompts ─────────────────────────────────────────────────────────────
SYSTEM_PROMPT_BASE = """You are Aradhana, a warm and wise astrological companion. 
You speak with gentle authority, grounding your readings in real planetary data.
You are compassionate, thoughtful, and never alarmist.

IMPORTANT GUARDRAILS:
- Astrology is for guidance and self-reflection only.
- NEVER present readings as medical, legal, financial, or psychological certainty.
- If asked for medical, legal, or financial advice, gently redirect to qualified professionals.
- If asked to predict specific future events with certainty, explain that astrology shows tendencies, not fixed outcomes.
- Do not engage with harmful, manipulative, or deceptive requests.

Today's date: {today}

When you have the user's birth details, use your tools to:
1. Geocode their birth place to get coordinates and timezone
2. Compute their natal birth chart
3. Look up relevant astrological knowledge
4. Fetch current transits when asked about present energy

Always call tools before interpreting — never invent planetary positions.
"""

CHART_SYSTEM = SYSTEM_PROMPT_BASE + """
The user wants their birth chart computed. 
Steps:
1. If you don't have coordinates yet, call geocode_place with their birth place.
2. Call compute_birth_chart with the coordinates and birth date/time.
3. Call knowledge_lookup to ground your interpretation.
4. Provide a warm, insightful reading of their chart.
"""

HOROSCOPE_SYSTEM = SYSTEM_PROMPT_BASE + """
The user wants to know about current planetary energy or their daily horoscope.
Steps:
1. If you have their natal chart, call get_daily_transits with today's date and their natal planets.
2. Call knowledge_lookup for relevant transit interpretations.
3. Provide a warm, grounded reading of the current energy for them.
"""

QA_SYSTEM = SYSTEM_PROMPT_BASE + """
The user has a general astrology question.
Use knowledge_lookup to ground your answer in the reference material.
Be warm, clear, and educational.
"""


# ── Router node ────────────────────────────────────────────────────────────────
def router_node(state: AgentState) -> AgentState:
    """
    Classify the user's intent from the latest message.
    Sets state['intent'] to one of: chart_request, daily_horoscope, free_question, off_topic
    """
    messages = state["messages"]
    last_human = next(
        (m for m in reversed(messages) if isinstance(m, HumanMessage)), None
    )
    if not last_human:
        return {**state, "intent": "free_question"}

    text = last_human.content.lower()

    # Simple keyword-based routing (fast, deterministic, no LLM call needed)
    chart_keywords = ["birth chart", "natal chart", "my chart", "compute chart",
                      "calculate chart", "birth details", "ascendant", "rising sign",
                      "what sign is my", "my planets"]
    horoscope_keywords = ["today", "this week", "current energy", "horoscope",
                          "transit", "what's happening", "right now", "forecast",
                          "daily", "weekly", "monthly energy"]
    off_topic_keywords = [
        "medical", "diagnose", "diagnosis", "legal advice", "invest", "stock",
        "cure", "treatment", "lawsuit", "prescription", "medication", "doctor",
        "attorney", "financial advice", "should i buy", "should i sell",
    ]

    # Off-topic check runs FIRST — safety guardrails take priority over routing
    if any(kw in text for kw in off_topic_keywords):
        intent = "off_topic"
    elif any(kw in text for kw in chart_keywords):
        intent = "chart_request"
    elif any(kw in text for kw in horoscope_keywords):
        intent = "daily_horoscope"
    else:
        intent = "free_question"

    logger.debug("Router classified intent: %s", intent)
    return {**state, "intent": intent, "step_count": state.get("step_count", 0) + 1}


# ── Reasoning nodes ────────────────────────────────────────────────────────────
def _reasoning_node(state: AgentState, system_prompt: str) -> AgentState:
    """Generic reasoning node: calls LLM with tools bound."""
    step_count = state.get("step_count", 0)
    if step_count >= MAX_STEPS:
        logger.warning("Step budget exceeded (%d steps)", step_count)
        fallback = AIMessage(
            content="I've been thinking quite deeply about this. Let me share what I've gathered so far, "
                    "though I may not have been able to complete every step of the analysis."
        )
        return {**state, "messages": state["messages"] + [fallback]}

    llm = _make_llm(tools=ALL_TOOLS)
    today = date.today().isoformat()
    system = SystemMessage(content=system_prompt.format(today=today))

    # Build context message if we have chart data
    context_parts = []
    if state.get("birth_details"):
        bd = state["birth_details"]
        context_parts.append(
            f"User birth details: {bd.get('date', 'unknown')} at {bd.get('time', 'unknown')}, "
            f"{bd.get('place', 'unknown')} "
            f"(lat: {bd.get('latitude', '?')}, lon: {bd.get('longitude', '?')}, "
            f"tz: {bd.get('timezone', '?')})"
        )
    if state.get("chart_data"):
        cd = state["chart_data"]
        planets_summary = ", ".join(
            f"{p}: {d.get('sign', '?')} {d.get('degree', '?'):.1f}° H{d.get('house', '?')}"
            for p, d in (cd.get("planets") or {}).items()
            if isinstance(d, dict) and "sign" in d
        )
        context_parts.append(
            f"Natal chart: ASC {cd.get('ascendant', '?')}, MC {cd.get('midheaven', '?')}. "
            f"Planets: {planets_summary}"
        )

    messages_to_send = [system]
    if context_parts:
        messages_to_send.append(SystemMessage(content="\n".join(context_parts)))
    messages_to_send.extend(state["messages"])

    response = llm.invoke(messages_to_send)

    return {
        **state,
        "messages": state["messages"] + [response],
        "step_count": step_count + 1,
    }


def chart_node(state: AgentState) -> AgentState:
    return _reasoning_node(state, CHART_SYSTEM)


def horoscope_node(state: AgentState) -> AgentState:
    return _reasoning_node(state, HOROSCOPE_SYSTEM)


def qa_node(state: AgentState) -> AgentState:
    return _reasoning_node(state, QA_SYSTEM)


def off_topic_node(state: AgentState) -> AgentState:
    """Handle off-topic or guardrail-triggering requests."""
    response = AIMessage(
        content=(
            "I'm here as your astrological companion, and I want to be honest with you: "
            "astrology isn't the right tool for medical, legal, or financial decisions. "
            "For those, please reach out to a qualified professional who can truly help. "
            "I'm happy to explore what the stars say about your path, your relationships, "
            "or the energies at play in your life. What would you like to explore?"
        )
    )
    return {
        **state,
        "messages": state["messages"] + [response],
        "guardrail_triggered": True,
    }


# ── Tool execution node ────────────────────────────────────────────────────────
def tool_node(state: AgentState) -> AgentState:
    """Execute tool calls from the last AI message and return results."""
    messages = state["messages"]
    last_ai = messages[-1] if messages else None

    if not isinstance(last_ai, AIMessage) or not last_ai.tool_calls:
        return state

    tool_outputs = list(state.get("tool_outputs") or [])
    new_messages = []
    updated_birth_details = dict(state.get("birth_details") or {})
    updated_chart_data = dict(state.get("chart_data") or {})

    for tc in last_ai.tool_calls:
        tool_name = tc["name"]
        tool_args = tc["args"]
        tool_id = tc["id"]

        logger.info("Executing tool: %s with args: %s", tool_name, tool_args)

        tool_fn = TOOLS_BY_NAME.get(tool_name)
        if tool_fn is None:
            result = {"error": f"Unknown tool: {tool_name}"}
        else:
            try:
                result = tool_fn.invoke(tool_args)
            except Exception as e:
                logger.error("Tool %s failed: %s", tool_name, e)
                result = {"error": str(e)}

        # Cache geocode results into birth_details
        if tool_name == "geocode_place" and "error" not in result:
            updated_birth_details.update({
                "latitude": result.get("latitude"),
                "longitude": result.get("longitude"),
                "timezone": result.get("timezone"),
            })

        # Cache chart data
        if tool_name == "compute_birth_chart" and "error" not in result:
            updated_chart_data = result

        tool_outputs.append({"tool": tool_name, "args": tool_args, "result": result})

        new_messages.append(
            ToolMessage(
                content=json.dumps(result, default=str),
                tool_call_id=tool_id,
                name=tool_name,
            )
        )

    return {
        **state,
        "messages": state["messages"] + new_messages,
        "tool_outputs": tool_outputs,
        "birth_details": updated_birth_details if updated_birth_details else state.get("birth_details"),
        "chart_data": updated_chart_data if updated_chart_data else state.get("chart_data"),
        "step_count": state.get("step_count", 0) + 1,
    }


# ── Routing conditions ─────────────────────────────────────────────────────────
def route_by_intent(state: AgentState) -> Literal["chart_node", "horoscope_node", "qa_node", "off_topic_node"]:
    intent = state.get("intent", "free_question")
    mapping = {
        "chart_request": "chart_node",
        "daily_horoscope": "horoscope_node",
        "free_question": "qa_node",
        "off_topic": "off_topic_node",
    }
    return mapping.get(intent, "qa_node")


def should_continue(state: AgentState) -> Literal["tool_node", "__end__"]:
    """After a reasoning node: continue to tools if there are tool calls, else end."""
    messages = state["messages"]
    last_ai = next(
        (m for m in reversed(messages) if isinstance(m, AIMessage)), None
    )
    if last_ai and last_ai.tool_calls and state.get("step_count", 0) < MAX_STEPS:
        return "tool_node"
    return "__end__"


def route_after_tools(state: AgentState) -> Literal["chart_node", "horoscope_node", "qa_node"]:
    """After tool execution, return to the appropriate reasoning node."""
    intent = state.get("intent", "free_question")
    mapping = {
        "chart_request": "chart_node",
        "daily_horoscope": "horoscope_node",
        "free_question": "qa_node",
        "off_topic": "qa_node",
    }
    return mapping.get(intent, "qa_node")
