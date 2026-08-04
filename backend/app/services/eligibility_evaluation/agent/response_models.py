from pydantic import BaseModel


class AnalyzerResponse(BaseModel):
    """
    Response from the analyzer node in the planning phase.
    """
    user_analysis: str
    handbook_search_queries: list[str]

class PlanResponse(BaseModel):
    """
    Response from the plan node in the planning phase.
    """
    plan: str


class SummaryResponse(BaseModel):
    """
    Response from the summary writing node.
    """
    summary: str


class ReviewResponse(BaseModel):
    """
    Response from the review node.
    """
    feedback: str
    is_summary_sufficient: bool
