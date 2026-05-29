"""
In-memory session store for conversation persistence.
Stores AgentState per session_id.
For production, replace with Redis or a database.
"""
from __future__ import annotations

import logging
import uuid
from typing import Dict, Optional

from langchain_core.messages import HumanMessage

from app.graph.state import AgentState

logger = logging.getLogger(__name__)

# session_id → AgentState
_sessions: Dict[str, AgentState] = {}


def create_session(birth_details: Optional[dict] = None) -> str:
    """Create a new session and return its ID."""
    session_id = str(uuid.uuid4())
    _sessions[session_id] = AgentState(
        messages=[],
        birth_details=birth_details,
        chart_data=None,
        intent=None,
        tool_outputs=[],
        guardrail_triggered=False,
        step_count=0,
    )
    logger.info("Created session %s", session_id)
    return session_id


def get_session(session_id: str) -> Optional[AgentState]:
    """Retrieve session state by ID."""
    return _sessions.get(session_id)


def update_session(session_id: str, state: AgentState) -> None:
    """Persist updated state back to the store."""
    _sessions[session_id] = state


def get_or_create_session(session_id: str, birth_details: Optional[dict] = None) -> AgentState:
    """Get existing session or create a new one with the given ID."""
    if session_id not in _sessions:
        _sessions[session_id] = AgentState(
            messages=[],
            birth_details=birth_details,
            chart_data=None,
            intent=None,
            tool_outputs=[],
            guardrail_triggered=False,
            step_count=0,
        )
    elif birth_details:
        # Merge new birth details — preserve existing resolved coords/timezone
        existing = dict(_sessions[session_id].get("birth_details") or {})
        # Only update fields that are actually provided (non-None)
        for k, v in birth_details.items():
            if v is not None:
                existing[k] = v
        _sessions[session_id]["birth_details"] = existing
    return _sessions[session_id]


def list_sessions() -> list:
    """List all active session IDs."""
    return list(_sessions.keys())


def delete_session(session_id: str) -> bool:
    """Delete a session."""
    if session_id in _sessions:
        del _sessions[session_id]
        return True
    return False
