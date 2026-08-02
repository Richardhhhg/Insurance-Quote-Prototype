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
    pass

class ConversationRequest(BaseModel):
    """
    Posting the user's message into the ai conversation agent.
    """
    user_message: str

class ConversationResponse(BaseModel):
    bot_message: str
    end_conversation: bool
    
class EvaluateRequest(BaseModel):
    pass

class EvaluateResponse(BaseModel):
    pass

class StatusRequest(BaseModel):
    pass

class StatusResponse(BaseModel):
    status: str

class SummaryRequest(BaseModel):
    pass

class SummaryResponse(BaseModel):
    eligbility_justification: str
    eligibility_status: str