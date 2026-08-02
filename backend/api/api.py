import asyncio

from starlette.requests import Request
from starlette.responses import FileResponse, JSONResponse
from starlette.routing import Route

from backend.api.schema import (
    ConversationRequest,
    ConversationResponse,
    EvaluateRequest,
    EvaluateResponse,
    ProfileRequest,
    ProfileResponse,
    StatusRequest,
    StatusResponse,
    SummaryRequest,
    SummaryResponse,
)


async def start_assessment(request: Request):
    data = await request.json()
    input_data = ProfileRequest(**data)
    # TODO: This should do something
    response = ProfileResponse()
    return response

async def conversation(request: Request):
    data = await request.json()
    input_data = ConversationRequest(**data)
    response = ConversationResponse(
        bot_message="This is a placeholder response from the AI conversation agent.",
        end_conversation=False
    )
    return response

async def start_evaluate(request: Request):
    data = await request.json()
    input_data = EvaluateRequest(**data)
    response = EvaluateResponse()
    return response

async def get_status(request: Request):
    data = await request.json()
    input_data = StatusRequest(**data)
    response = StatusResponse(status="This is a placeholder status.")
    return response

async def get_summary(request: Request):
    data = await request.json()
    input_data = SummaryRequest(**data)
    response = SummaryResponse(
        eligbility_justification="This is a placeholder justification.",
        eligibility_status="This is a placeholder status."
    )
    return response

routes = [
    Route("/api/assessment", start_assessment, methods=["POST"]),
    Route("/api/assessments/{id}/chat/user", conversation, methods=["POST"]),
    Route("/api/assessments/{id}/evaluate", start_evaluate, methods=["POST"]),
    Route("/api/assessments/{id}/status", get_status, methods=["GET"]),
    Route("/api/assessments/{id}/summary", get_summary, methods=["GET"])
]