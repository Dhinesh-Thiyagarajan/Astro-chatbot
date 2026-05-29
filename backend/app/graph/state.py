"""Shared state schema for the AstroAgent graph."""
from __future__ import annotations

from typing import Annotated, Any, Dict, List, Optional, Sequence
from typing_extensions import TypedDict

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class BirthDetails(TypedDict, total=False):
    """Validated birth details provided by the user."""
    date: str          # ISO format: YYYY-MM-DD
    time: str          # HH:MM (24h), may be None if unknown
    place: str         # Raw place name as entered
    latitude: float
    longitude: float
    timezone: str      # IANA timezone string, e.g. "America/New_York"


class ChartData(TypedDict, total=False):
    """Computed natal chart data."""
    planets: Dict[str, Any]   # planet name → {sign, degree, house, retrograde}
    houses: Dict[str, Any]    # house number → {sign, degree}
    ascendant: str
    midheaven: str
    computed_at: str          # ISO timestamp


class AgentState(TypedDict):
    """Full state passed through the LangGraph graph."""
    # Conversation history (append-only via add_messages reducer)
    messages: Annotated[Sequence[BaseMessage], add_messages]

    # User birth details (set once, reused across turns)
    birth_details: Optional[BirthDetails]

    # Cached natal chart (computed once per session)
    chart_data: Optional[ChartData]

    # Intent classified by the router node
    # Values: "chart_request" | "daily_horoscope" | "free_question" | "off_topic"
    intent: Optional[str]

    # Tool outputs accumulated during the current turn
    tool_outputs: List[Dict[str, Any]]

    # Safety flag: set True if a guardrail was triggered
    guardrail_triggered: bool

    # Step counter to enforce a max-steps budget
    step_count: int
