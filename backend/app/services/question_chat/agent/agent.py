from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph

from backend.app.services.question_chat.agent.prompts import (
    end_conversation_prompt,
    question_prompt,
)
from backend.app.services.question_chat.agent.response_models import (
    AskQuestionResponse,
    EndConversationResponse,
)
from backend.app.services.question_chat.agent.states import (
    OverallState,
)


class Agent:
    def __init__(self):
        self.graph = self._build_graph()

    def invoke(self, user_message: str, thread_id: str, user_profile: dict) -> dict:
        if not user_message:
            initial_messages = [
                HumanMessage(
                    content=(
                        f"Applicant profile: {user_profile}. "
                        "Ask the first underwriting follow-up question."
                    )
                )
            ]
        else:
            initial_messages = [HumanMessage(content=user_message)]
        return self.graph.invoke(
            {
                "messages": initial_messages,
                "end_conversation": False,
            },
            config={"configurable": {"thread_id": thread_id}},
        )

    def _build_graph(self):
        base_llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
        )
        self.end_convo_llm = base_llm.with_structured_output(EndConversationResponse)
        self.ask_question_llm = base_llm.with_structured_output(AskQuestionResponse)
        memory_checkpointer = InMemorySaver()

        builder = StateGraph(OverallState)
        builder.add_node("check_is_done", self.check_is_done)
        builder.add_node("ask_question", self.ask_question)
        builder.add_edge(START, "check_is_done")
        builder.add_conditional_edges(
            "check_is_done",
            self.check_is_done_route,
            {
                "end": END,
                "ask_question": "ask_question",
            },
        )
        builder.add_edge("ask_question", END)
        return builder.compile(checkpointer=memory_checkpointer)

    def check_is_done(self, state: OverallState) -> dict:
        messages = state.get("messages") or []
        # First turn: only the profile kickoff exists — skip Gemini.
        if not any(getattr(m, "type", None) == "ai" for m in messages):
            return {"end_conversation": False}

        prompt = [SystemMessage(content=end_conversation_prompt.strip())] + messages
        response = self.end_convo_llm.invoke(prompt)
        if response.end_conversation:
            return {
                "end_conversation": True,
                "messages": [
                    AIMessage(content="N/A")
                ],
            }
        return {"end_conversation": False}

    def check_is_done_route(self, state: OverallState) -> str:
        if state["end_conversation"]:
            return "end"
        return "ask_question"

    def ask_question(self, state: OverallState) -> dict:
        prompt = [SystemMessage(content=question_prompt.strip())] + state["messages"]
        response = self.ask_question_llm.invoke(prompt)
        return {
            "end_conversation": False,
            "messages": [AIMessage(content=response.question)],
        }
