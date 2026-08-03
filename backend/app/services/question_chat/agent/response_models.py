from pydantic import BaseModel


class EndConversationResponse(BaseModel):
    """
    Response from the AI about whether or not to end the conversation.
    """
    end_conversation: bool

class AskQuestionResponse(BaseModel):
    """
    Response from the AI about whether or not to ask a question.
    """
    question: str