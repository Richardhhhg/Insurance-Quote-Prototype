import operator
from typing import Annotated, TypedDict


class OverallState(TypedDict):
    """
    The overall state of the evaluation.
    """
    user_profile: dict
    questioning_messages: list
    user_analysis: str
    handbook_search_queries: list[str]
    handbook_results: Annotated[list[str], operator.add]
    plan: str
    summary: str
    status: str
    feedback: str
    is_summary_sufficient: bool
