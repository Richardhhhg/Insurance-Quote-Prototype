import os
from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv
from starlette.applications import Starlette
from starlette.responses import FileResponse
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles

from backend.api.api import routes as api_routes
from backend.app.orchestration.store import AssessmentStore
from backend.app.services.eligibility_evaluation.eligibility_evaluation import (
    EligibilityEvaluation,
)
from backend.app.services.question_chat.question_chat import QuestionChat

BACKEND_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BACKEND_DIR.parent / "frontend"

load_dotenv(BACKEND_DIR / ".env")
if gemini_key := os.getenv("GEMINI_API_KEY"):
    os.environ.setdefault("GOOGLE_API_KEY", gemini_key)


async def index(request):
    return FileResponse(FRONTEND_DIR / "index.html")


@asynccontextmanager
async def lifespan(app: Starlette):
    app.state.store = AssessmentStore()
    app.state.question_chat = QuestionChat()
    app.state.eligibility_evaluation = EligibilityEvaluation()
    yield


routes = [
    *api_routes,
    Route("/", index),
    Mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static"),
]

app = Starlette(routes=routes, lifespan=lifespan)
