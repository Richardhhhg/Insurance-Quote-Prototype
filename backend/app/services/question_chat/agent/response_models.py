from pydantic import BaseModel


class AIQuestionModel(BaseModel):
    question: str
    end_conversation: bool