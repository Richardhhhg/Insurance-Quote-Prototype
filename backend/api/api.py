import asyncio

from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.routing import Route

from backend.api.schema import (
    ConversationRequest,
    ConversationResponse,
    EvaluateResponse,
    EvaluationProgressResponse,
    ProfileRequest,
    ProfileResponse,
    SummaryResponse,
)
from backend.app.services.eligibility_evaluation.data import (
    EligibilityEvaluationInput,
)
from backend.app.services.question_chat.data import QuestionChatInput


async def start_assessment(request: Request):
    data = await request.json()
    input_data = ProfileRequest(**data)
    store = request.app.state.store
    assessment = store.create(input_data.model_dump())
    return JSONResponse(ProfileResponse(id=assessment.id).model_dump())


async def conversation(request: Request):
    assessment_id = request.path_params["id"]
    data = await request.json()
    input_data = ConversationRequest(**data)
    question_chat = request.app.state.question_chat
    store = request.app.state.store
    assessment = store.get(assessment_id)
    chat_output = await asyncio.to_thread(
        question_chat.invoke,
        QuestionChatInput(
            user_message=input_data.user_message,
            thread_id=assessment_id,
            user_profile=assessment.user_profile,
        ),
    )
    store.update_chat(
        assessment_id, chat_output.messages, chat_output.end_conversation
    )
    return JSONResponse(
        ConversationResponse(
            bot_message=chat_output.bot_message,
            end_conversation=chat_output.end_conversation,
        ).model_dump()
    )


async def start_evaluate(request: Request):
    assessment_id = request.path_params["id"]
    store = request.app.state.store
    eligibility_evaluation = request.app.state.eligibility_evaluation
    assessment = store.get(assessment_id)
    input_data = EligibilityEvaluationInput(
        user_profile=assessment.user_profile,
        questioning_messages=assessment.messages,
    )

    result = await asyncio.to_thread(
        eligibility_evaluation.invoke, input_data
    )
    store.save_evaluation(assessment_id, result.summary, result.status)
    return JSONResponse(EvaluateResponse().model_dump())


async def get_evaluation_progress(request: Request):
    assessment_id = request.path_params["id"]
    store = request.app.state.store
    assessment = store.get(assessment_id)
    if assessment.summary is not None and assessment.status is not None:
        complete = True
    else:
        complete = False
    return JSONResponse(
        EvaluationProgressResponse(evaluation_complete=complete).model_dump()
    )


async def get_summary(request: Request):
    assessment_id = request.path_params["id"]
    store = request.app.state.store
    assessment = store.get(assessment_id)
    return JSONResponse(
        SummaryResponse(
            eligbility_justification=assessment.summary or "",
            eligibility_status=assessment.status or "",
        ).model_dump()
    )


routes = [
    Route("/api/assessment", start_assessment, methods=["POST"]),
    Route("/api/assessments/{id}/chat/user", conversation, methods=["POST"]),
    Route("/api/assessments/{id}/evaluate", start_evaluate, methods=["POST"]),
    Route("/api/assessments/{id}/progress", get_evaluation_progress, methods=["GET"]),
    Route("/api/assessments/{id}/summary", get_summary, methods=["GET"])
]
