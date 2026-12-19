import operator
from typing import Annotated, TypedDict


class ResearchState(TypedDict):
    """Shared state across LangGraph nodes. File: app/models/state.py:5"""

    query: str
    documents: Annotated[list[dict], operator.add]
    summary: str
    fact_check: str
    citations: list[dict]
    final_answer: str
