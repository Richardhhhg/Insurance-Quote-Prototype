import os

from langchain_core.documents import Document
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import create_react_agent
from pypdf import PdfReader

from backend.app.services.eligibility_evaluation.agent.prompts import (
    analyzer_prompt,
    plan_prompt,
    review_prompt,
    summary_prompt,
)
from backend.app.services.eligibility_evaluation.agent.response_models import (
    AnalyzerResponse,
    PlanResponse,
    ReviewResponse,
    SummaryResponse,
)
from backend.app.services.eligibility_evaluation.agent.states import OverallState
from backend.app.services.eligibility_evaluation.agent.tools import (
    make_consult_handbook,
)

HANDBOOK_PATH = os.path.join(os.path.dirname(__file__), "underwriting-handbook.pdf")


class Agent:
    def __init__(self):
        self.vector_store = self._build_vector_store()
        self.graph = self._build_graph()

    def invoke(self, user_profile: dict, questioning_messages: list) -> dict:
        return self.graph.invoke(
            {
                "user_profile": user_profile,
                "questioning_messages": questioning_messages,
                "handbook_results": [],
            }
        )

    def _build_vector_store(self) -> InMemoryVectorStore:
        reader = PdfReader(HANDBOOK_PATH)
        pages = [
            Document(
                page_content=page.extract_text() or "",
                metadata={"page": i + 1},
            )
            for i, page in enumerate(reader.pages)
        ]
        embeddings = GoogleGenerativeAIEmbeddings(model="models/text-embedding-004")
        return InMemoryVectorStore.from_documents(pages, embeddings)

    def _build_graph(self):
        base_llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")
        self.analyzer_llm = base_llm.with_structured_output(AnalyzerResponse)
        self.plan_llm = base_llm.with_structured_output(PlanResponse)
        self.summary_llm = base_llm.with_structured_output(SummaryResponse)
        self.review_agent_llm = base_llm

        builder = StateGraph(OverallState)
        builder.add_node("analyze_client", self.analyze_client)
        builder.add_node(
            "retrieve_handbook_information", self.retrieve_handbook_information
        )
        builder.add_node("make_plan", self.make_plan)
        builder.add_node("write_summary", self.write_summary)
        builder.add_node("review", self.review)
        builder.add_edge(START, "analyze_client")
        builder.add_edge("analyze_client", "retrieve_handbook_information")
        builder.add_edge("retrieve_handbook_information", "make_plan")
        builder.add_edge("make_plan", "write_summary")
        builder.add_edge("write_summary", "review")
        builder.add_conditional_edges(
            "review",
            self.review_route,
            {"end": END, "write_summary": "write_summary"},
        )
        return builder.compile()

    def analyze_client(self, state: OverallState) -> dict:
        """
        First planning node. Analyzes the client and proposes semantic queries
        to run against the underwriting handbook.
        """
        response = self.analyzer_llm.invoke(
            [
                SystemMessage(content=analyzer_prompt.strip()),
                HumanMessage(content=self._format_client_context(state)),
            ]
        )
        return {
            "user_analysis": response.user_analysis,
            "handbook_search_queries": response.handbook_search_queries,
        }

    def retrieve_handbook_information(self, state: OverallState) -> dict:
        """
        Second planning node. Runs each of the analyzer's queries against the
        page-chunked handbook and appends the excerpts to `handbook_results`.
        """
        hits: list[str] = []
        for query in state.get("handbook_search_queries") or []:
            docs = self.vector_store.similarity_search(query, k=3)
            for d in docs:
                hits.append(
                    f"[Page {d.metadata.get('page', '?')}] {d.page_content}"
                )
        return {"handbook_results": hits}

    def make_plan(self, state: OverallState) -> dict:
        """
        Third planning node. Builds the evaluation plan from the analysis and
        retrieved handbook excerpts.
        """
        context = (
            f"{self._format_client_context(state)}\n\n"
            f"User analysis:\n{state.get('user_analysis', '')}\n\n"
            f"Handbook excerpts:\n{self._format_handbook_results(state)}"
        )
        response = self.plan_llm.invoke(
            [
                SystemMessage(content=plan_prompt.strip()),
                HumanMessage(content=context),
            ]
        )
        return {"plan": response.plan}

    def write_summary(self, state: OverallState) -> dict:
        """
        Drafts the underwriting summary and status. Incorporates reviewer
        feedback if we are coming back around from the review node.
        """
        context = (
            f"{self._format_client_context(state)}\n\n"
            f"Plan:\n{state.get('plan', '')}\n\n"
            f"Handbook excerpts:\n{self._format_handbook_results(state)}"
        )
        if state.get("feedback"):
            context += (
                f"\n\nReviewer feedback on the previous draft:\n{state['feedback']}"
            )
        response = self.summary_llm.invoke(
            [
                SystemMessage(content=summary_prompt.strip()),
                HumanMessage(content=context),
            ]
        )
        return {"summary": response.summary, "status": response.status}

    def review(self, state: OverallState) -> dict:
        """
        Review phase. A small ReAct sub-agent can optionally consult the
        handbook to verify claims, then returns a structured verdict.
        """
        review_hits: list[str] = []
        consult_handbook = make_consult_handbook(self.vector_store, review_hits)
        react_agent = create_react_agent(
            model=self.review_agent_llm,
            tools=[consult_handbook],
            prompt=review_prompt.strip(),
            response_format=ReviewResponse,
        )
        context = (
            f"{self._format_client_context(state)}\n\n"
            f"Plan:\n{state.get('plan', '')}\n\n"
            f"Handbook excerpts already retrieved:\n"
            f"{self._format_handbook_results(state)}\n\n"
            f"Eligibility status: {state.get('status', '')}\n\n"
            f"Eligibility summary to review:\n{state.get('summary', '')}"
        )
        result = react_agent.invoke(
            {"messages": [HumanMessage(content=context)]}
        )
        parsed: ReviewResponse = result["structured_response"]
        return {
            "feedback": parsed.feedback,
            "is_summary_sufficient": parsed.is_summary_sufficient,
            "handbook_results": review_hits,
        }

    def review_route(self, state: OverallState) -> str:
        if state.get("is_summary_sufficient"):
            return "end"
        return "write_summary"

    def _format_client_context(self, state: OverallState) -> str:
        profile = state.get("user_profile") or {}
        profile_lines = (
            "\n".join(f"- {k}: {v}" for k, v in profile.items()) or "(none)"
        )
        transcript_lines: list[str] = []
        for m in state.get("questioning_messages") or []:
            role = (
                getattr(m, "type", None)
                or getattr(m, "role", None)
                or (m.get("role") if isinstance(m, dict) else "message")
            )
            content = (
                getattr(m, "content", None)
                if not isinstance(m, dict)
                else m.get("content")
            )
            transcript_lines.append(f"{role}: {content if content is not None else m}")
        transcript = "\n".join(transcript_lines) or "(none)"
        return (
            f"User profile:\n{profile_lines}\n\nQuestioning transcript:\n{transcript}"
        )

    def _format_handbook_results(self, state: OverallState) -> str:
        results = state.get("handbook_results") or []
        return "\n\n".join(results) if results else "(none)"
