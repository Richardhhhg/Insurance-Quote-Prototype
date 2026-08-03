from typing import Annotated, TypedDict

from langgraph.graph import add_messages
from pydantic import BaseModel


class OverallState(TypedDict):
    """
    Represents the overall state of the conversation.
    """
    messages: Annotated[list, add_messages]
    end_conversation: bool