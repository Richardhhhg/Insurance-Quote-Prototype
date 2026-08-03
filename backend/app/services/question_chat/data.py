from dataclasses import dataclass


@dataclass(slots=True)
class QuestionChatInput:
    user_message: str
    thread_id: str


@dataclass(slots=True)
class QuestionChatOutput:
    messages: list
    bot_message: str
    end_conversation: bool
