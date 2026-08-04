from contextlib import asynccontextmanager

from starlette.applications import Starlette

from backend.api.api import routes
from backend.app.orchestration.store import AssessmentStore
from backend.app.services.eligibility_evaluation.eligibility_evaluation import (
    EligibilityEvaluation,
)
from backend.app.services.question_chat.question_chat import QuestionChat


@asynccontextmanager
async def lifespan(app: Starlette):
    app.state.store = AssessmentStore()
    app.state.question_chat = QuestionChat()
    app.state.eligibility_evaluation = EligibilityEvaluation()
    yield


app = Starlette(routes=routes, lifespan=lifespan)
