import uuid
from dataclasses import dataclass, field


@dataclass
class Assessment:
    """
    Object for representing an eligibility assessment pipeline. Contains all information from the original user profile
    to the summary of the eligibility assessment and the final status.
    """
    id: str
    user_profile: dict
    messages: list = field(default_factory=list)
    end_conversation: bool = False
    summary: str | None = None
    status: str | None = None


class AssessmentStore:
    def __init__(self):
        self._assessments: dict[str, Assessment] = {}

    def create(self, user_profile: dict) -> Assessment:
        assessment_id = str(uuid.uuid4())
        assessment = Assessment(id=assessment_id, user_profile=user_profile)
        self._assessments[assessment_id] = assessment
        return assessment

    def get(self, assessment_id: str) -> Assessment:
        return self._assessments[assessment_id]

    def update_chat(
        self,
        assessment_id: str,
        messages: list,
        end_conversation: bool,
    ) -> Assessment:
        assessment = self._assessments[assessment_id]
        assessment.messages = messages
        assessment.end_conversation = end_conversation
        return assessment

    def save_evaluation(
        self,
        assessment_id: str,
        summary: str,
        status: str,
    ) -> Assessment:
        assessment = self._assessments[assessment_id]
        assessment.summary = summary
        assessment.status = status
        return assessment
