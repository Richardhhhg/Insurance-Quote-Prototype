from dataclasses import dataclass, field


@dataclass(slots=True)
class EligibilityEvaluationInput:
    user_profile: dict
    questioning_messages: list = field(default_factory=list)


@dataclass(slots=True)
class EligibilityEvaluationOutput:
    summary: str
    status: str
