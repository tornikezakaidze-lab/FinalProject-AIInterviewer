import logging
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.llm import LLMError
from app.services import interview as interview_service
from app.services import summary as summary_service
from app.storage.store import store
from app.schemas import (
    AnswerRequest,
    InterviewSummary,
    StartRequest,
    StartResponse,
    TurnResponse,
)


logging.basicConfig(level=logging.INFO)

app = FastAPI(title="AI Interviewer")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/interviews", response_model=StartResponse)
def start_interview(req: StartRequest) -> StartResponse:
    try:
        session = interview_service.start_interview(req.department, req.position)
        return StartResponse(
            session_id=session.id,
            question=session.messages[-1].text,
        )
    except LLMError as e:
        raise HTTPException(status_code=502, detail=str(e)) from e


@app.post(
    "/api/interviews/{interview_id}/answers",
    response_model=TurnResponse,
)
def answer_interview(interview_id: str, req: AnswerRequest) -> TurnResponse:
    try:
        session = store.get_session(interview_id)
        if session is None:
            raise HTTPException(
                status_code=404,
                detail="ინტერვიუ ვერ მოიძებნა",
            )
        if session.status != "active":
            raise HTTPException(
                status_code=400,
                detail="ინტერვიუ უკვე დასრულებულია",
            )
        return interview_service.handle_answer(session, req.answer)
    except LLMError as e:
        raise HTTPException(status_code=502, detail=str(e)) from e


@app.post(
    "/api/interviews/{interview_id}/summary",
    response_model=InterviewSummary,
)
def summarize_interview(interview_id: str) -> InterviewSummary:
    try:
        session = store.get_session(interview_id)
        if session is None:
            raise HTTPException(
                status_code=404,
                detail="ინტერვიუ ვერ მოიძებნა",
            )
        if not session.messages:
            raise HTTPException(
                status_code=400,
                detail="ინტერვიუში დიალოგი არ არის",
            )
        return summary_service.generate_summary(session)
    except LLMError as e:
        raise HTTPException(status_code=502, detail=str(e)) from e


STATIC_DIR = Path("app/static")
if STATIC_DIR.exists():
    app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")