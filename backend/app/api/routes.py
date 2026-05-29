"""
FastAPI routes for the AstroAgent.
Provides:
  POST /api/sessions          — create a session
  GET  /api/sessions/{id}     — get session info
  POST /api/chat/stream       — streaming chat (SSE)
  POST /api/chat              — non-streaming chat (for evals)
  DELETE /api/sessions/{id}   — delete session
"""
from __future__ import annotations

import json
import logging
import uuid
from datetime import datetime
from typing import AsyncGenerator

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from app.api.models import (
    ChatRequest,
    SessionCreateRequest,
    SessionResponse,
)
from app.api.session_store import (
    create_session,
    get_session,
    get_or_create_session,
    update_session,
    delete_session,
)
from app.graph.builder import get_graph
from app.graph.state import AgentState

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api")


# ── Session endpoints ──────────────────────────────────────────────────────────

@router.post("/sessions", response_model=SessionResponse)
async def create_new_session(body: SessionCreateRequest):
    """Create a new conversation session."""
    birth_details = body.birth_details.model_dump() if body.birth_details else None
    session_id = create_session(birth_details=birth_details)
    return SessionResponse(
        session_id=session_id,
        birth_details=birth_details,
        chart_computed=False,
    )


@router.get("/sessions/{session_id}", response_model=SessionResponse)
async def get_session_info(session_id: str):
    """Get session info including whether a chart has been computed."""
    state = get_session(session_id)
    if state is None:
        raise HTTPException(status_code=404, detail="Session not found")
    return SessionResponse(
        session_id=session_id,
        birth_details=state.get("birth_details"),
        chart_computed=bool(state.get("chart_data")),
    )


@router.delete("/sessions/{session_id}")
async def remove_session(session_id: str):
    """Delete a session."""
    if not delete_session(session_id):
        raise HTTPException(status_code=404, detail="Session not found")
    return {"deleted": True}


# ── Chat endpoints ─────────────────────────────────────────────────────────────

async def _run_graph_streaming(
    state: AgentState,
) -> AsyncGenerator[str, None]:
    """
    Run the graph and yield SSE-formatted events.
    Event types:
      - token: streaming text token
      - tool_start: tool call beginning
      - tool_end: tool call result
      - done: final event with full response
      - error: error event
    """
    graph = get_graph()
    full_response = ""
    tool_calls_seen = set()

    try:
        async for event in graph.astream_events(state, version="v2"):
            kind = event.get("event")
            name = event.get("name", "")
            data = event.get("data", {})

            # Stream AI text tokens
            if kind == "on_chat_model_stream":
                chunk = data.get("chunk")
                if chunk and hasattr(chunk, "content") and chunk.content:
                    token = chunk.content
                    full_response += token
                    yield _sse_event("token", {"text": token})

            # Tool call starting
            elif kind == "on_tool_start":
                tool_id = event.get("run_id", "")
                if tool_id not in tool_calls_seen:
                    tool_calls_seen.add(tool_id)
                    yield _sse_event("tool_start", {
                        "tool": name,
                        "input": data.get("input", {}),
                    })

            # Tool call finished
            elif kind == "on_tool_end":
                output = data.get("output")
                if output is not None:
                    # Truncate large outputs for the stream
                    output_str = str(output)
                    if len(output_str) > 500:
                        output_str = output_str[:500] + "... [truncated]"
                    yield _sse_event("tool_end", {
                        "tool": name,
                        "output_preview": output_str,
                    })

        yield _sse_event("done", {"full_response": full_response})

    except Exception as e:
        logger.error("Graph streaming error: %s", e, exc_info=True)
        yield _sse_event("error", {"message": str(e)})


def _sse_event(event_type: str, data: dict) -> str:
    """Format a Server-Sent Event."""
    payload = json.dumps({"type": event_type, **data})
    return f"data: {payload}\n\n"


@router.post("/chat/stream")
async def chat_stream(body: ChatRequest):
    """
    Streaming chat endpoint using Server-Sent Events.
    The client should use EventSource or fetch with streaming.
    """
    # Get or create session
    birth_details = body.birth_details.model_dump() if body.birth_details else None
    state = get_or_create_session(body.session_id, birth_details=birth_details)

    # Add the new user message
    state["messages"] = list(state["messages"]) + [HumanMessage(content=body.message)]
    # Reset per-turn state
    state["intent"] = None
    state["step_count"] = 0
    state["guardrail_triggered"] = False

    async def generate():
        graph = get_graph()
        full_response = ""
        tool_calls_seen: set = set()
        final_state_holder: list = []

        try:
            async for event in graph.astream_events(state, version="v2"):
                kind = event.get("event")
                name = event.get("name", "")
                data = event.get("data", {})

                if kind == "on_chat_model_stream":
                    chunk = data.get("chunk")
                    if chunk and hasattr(chunk, "content") and chunk.content:
                        # Filter out thinking tokens (Gemini returns these as separate chunks)
                        content = chunk.content
                        if isinstance(content, list):
                            # Gemini sometimes returns list of parts
                            for part in content:
                                if isinstance(part, dict) and part.get("type") == "text":
                                    token = part.get("text", "")
                                    if token:
                                        full_response += token
                                        yield _sse_event("token", {"text": token})
                        elif isinstance(content, str) and content:
                            full_response += content
                            yield _sse_event("token", {"text": content})

                elif kind == "on_tool_start":
                    run_id = event.get("run_id", "")
                    if run_id not in tool_calls_seen:
                        tool_calls_seen.add(run_id)
                        yield _sse_event("tool_start", {
                            "tool": name,
                            "input": data.get("input", {}),
                        })

                elif kind == "on_tool_end":
                    output = data.get("output")
                    if output is not None:
                        output_str = str(output)
                        if len(output_str) > 300:
                            output_str = output_str[:300] + "..."
                        yield _sse_event("tool_end", {
                            "tool": name,
                            "output_preview": output_str,
                        })

                elif kind == "on_chain_end" and name == "LangGraph":
                    output_data = data.get("output")
                    if isinstance(output_data, dict) and "messages" in output_data:
                        final_state_holder.append(output_data)

            # Persist state — no second invocation
            if final_state_holder:
                merged = {**state, **final_state_holder[-1]}
                update_session(body.session_id, merged)
            else:
                update_session(body.session_id, state)

            yield _sse_event("done", {"full_response": full_response})

        except Exception as e:
            logger.error("Streaming error: %s", e, exc_info=True)
            yield _sse_event("error", {"message": "An error occurred. Please try again."})

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


@router.post("/chat")
async def chat_sync(body: ChatRequest):
    """
    Non-streaming chat endpoint. Used by the eval harness.
    Returns the full response after the graph completes.
    """
    birth_details = body.birth_details.model_dump() if body.birth_details else None
    state = get_or_create_session(body.session_id, birth_details=birth_details)

    state["messages"] = list(state["messages"]) + [HumanMessage(content=body.message)]
    state["intent"] = None
    state["step_count"] = 0
    state["guardrail_triggered"] = False

    graph = get_graph()

    try:
        final_state = await graph.ainvoke(state)
        update_session(body.session_id, final_state)

        # Extract the last AI message
        last_ai = next(
            (m for m in reversed(final_state["messages"]) if isinstance(m, AIMessage)),
            None,
        )
        response_text = last_ai.content if last_ai else ""

        # Collect tool calls made during this turn
        tool_calls = [
            {"tool": to["tool"], "args": to["args"]}
            for to in (final_state.get("tool_outputs") or [])
        ]

        return {
            "response": response_text,
            "session_id": body.session_id,
            "intent": final_state.get("intent"),
            "tool_calls": tool_calls,
            "guardrail_triggered": final_state.get("guardrail_triggered", False),
            "step_count": final_state.get("step_count", 0),
            "chart_computed": bool(final_state.get("chart_data")),
        }

    except Exception as e:
        logger.error("Chat error: %s", e, exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
