from backend.app.services.eligibility_evaluation.agent.agent import Agent
from backend.app.services.eligibility_evaluation.data import (
    EligibilityEvaluationInput,
    EligibilityEvaluationOutput,
)


class EligibilityEvaluation:
    def __init__(self):
        self.agent = Agent()

    def invoke(
        self, input_data: EligibilityEvaluationInput
    ) -> EligibilityEvaluationOutput:
        result = self.agent.invoke(
            user_profile=input_data.user_profile,
            questioning_messages=input_data.questioning_messages,
        )
        return EligibilityEvaluationOutput(
            summary=result.get("summary", ""),
            feedback=result.get("feedback", ""),
            is_summary_sufficient=result.get("is_summary_sufficient", False),
        )
