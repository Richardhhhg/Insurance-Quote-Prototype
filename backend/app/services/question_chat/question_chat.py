from backend.app.services.question_chat.agent.agent import Agent
from backend.app.services.question_chat.data import (
    QuestionChatInput,
    QuestionChatOutput,
)


class QuestionChat:
    def __init__(self):
        self.agent = Agent()

    def invoke(self, input: QuestionChatInput) -> QuestionChatOutput:
        bot_response = self.agent.invoke(
            input.user_message, input.thread_id, input.user_profile
        )
        return QuestionChatOutput(
            messages=bot_response["messages"],
            bot_message=bot_response["messages"][-1].content,
            end_conversation=bot_response["end_conversation"],
        )
