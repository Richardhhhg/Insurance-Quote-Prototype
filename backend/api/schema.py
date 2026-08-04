from pydantic import BaseModel


class ProfileRequest(BaseModel):
    """
    Posting the user's profile into the backend.
    """
    age: int
    sex: str
    smoker: bool
    coverage: float

class ProfileResponse(BaseModel):
    id: str

class ConversationRequest(BaseModel):
    """
    Posting the user's message into the ai conversation agent. The first call
    of an assessment should send an empty `user_message` so the AI asks the
    initial question.
    """
    user_message: str = ""

class ConversationResponse(BaseModel):
    bot_message: str
    end_conversation: bool
    
class EvaluateRequest(BaseModel):
    pass

class EvaluateResponse(BaseModel):
    pass

class EvaluationProgressRequest(BaseModel):
    pass

class EvaluationProgressResponse(BaseModel):
    evaluation_complete: bool

class SummaryRequest(BaseModel):
    pass

class SummaryResponse(BaseModel):
    eligbility_justification: str
    eligibility_status: str