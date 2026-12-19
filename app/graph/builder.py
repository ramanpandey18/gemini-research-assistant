"""LangGraph StateGraph: Sequential Research Assistant. File: app/graph/builder.py:1"""

from langgraph.graph import END, START, StateGraph

from app.agents.nodes import (
    citation_node,
    fact_check_node,
    search_node,
    summarizer_node,
)
from app.models.state import ResearchState


def build_graph():
    workflow = StateGraph(ResearchState)
    workflow.add_node("search", search_node)
    workflow.add_node("summarize", summarizer_node)
    workflow.add_node("fact_check", fact_check_node)
    workflow.add_node("cite", citation_node)

    workflow.add_edge(START, "search")
    workflow.add_edge("search", "summarize")
    workflow.add_edge("summarize", "fact_check")
    workflow.add_edge("fact_check", "cite")
    workflow.add_edge("cite", END)

    return workflow.compile()


graph = build_graph()
