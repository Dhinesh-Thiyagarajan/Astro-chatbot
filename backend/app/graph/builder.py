"""
Builds and compiles the AstroAgent LangGraph graph.

Graph topology:
  START
    └─► router_node
          └─► [chart_node | horoscope_node | qa_node | off_topic_node]
                └─► should_continue?
                      ├─► tool_node ──► route_after_tools ──► [chart_node | horoscope_node | qa_node]
                      └─► END
"""
from __future__ import annotations

from langgraph.graph import StateGraph, START, END

from app.graph.state import AgentState
from app.graph.nodes import (
    router_node,
    chart_node,
    horoscope_node,
    qa_node,
    off_topic_node,
    tool_node,
    route_by_intent,
    should_continue,
    route_after_tools,
)


def build_graph():
    """Build and compile the AstroAgent graph."""
    builder = StateGraph(AgentState)

    # Add nodes
    builder.add_node("router", router_node)
    builder.add_node("chart_node", chart_node)
    builder.add_node("horoscope_node", horoscope_node)
    builder.add_node("qa_node", qa_node)
    builder.add_node("off_topic_node", off_topic_node)
    builder.add_node("tool_node", tool_node)

    # Entry point
    builder.add_edge(START, "router")

    # Router → intent-specific reasoning node
    builder.add_conditional_edges(
        "router",
        route_by_intent,
        {
            "chart_node": "chart_node",
            "horoscope_node": "horoscope_node",
            "qa_node": "qa_node",
            "off_topic_node": "off_topic_node",
        },
    )

    # Off-topic always ends
    builder.add_edge("off_topic_node", END)

    # Reasoning nodes → check if tools needed
    for node_name in ["chart_node", "horoscope_node", "qa_node"]:
        builder.add_conditional_edges(
            node_name,
            should_continue,
            {
                "tool_node": "tool_node",
                "__end__": END,
            },
        )

    # After tools → back to appropriate reasoning node
    builder.add_conditional_edges(
        "tool_node",
        route_after_tools,
        {
            "chart_node": "chart_node",
            "horoscope_node": "horoscope_node",
            "qa_node": "qa_node",
        },
    )

    return builder.compile()


# Singleton compiled graph
_graph = None


def get_graph():
    global _graph
    if _graph is None:
        _graph = build_graph()
    return _graph
