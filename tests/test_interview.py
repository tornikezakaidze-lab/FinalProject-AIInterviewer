import importlib

import pytest

from app.schemas import InterviewSession, Message, Topic, TurnResult


@pytest.fixture
def interview_service(tmp_path, monkeypatch):
    monkeypatch.setenv("GCP_PROJECT", "test-project")
    service = importlib.import_module("app.services.interview")
    store_module = importlib.import_module("app.storage.store")

    monkeypatch.setattr(store_module, "DATA_DIR", tmp_path)
    monkeypatch.setattr(service.settings, "min_questions", 5)
    monkeypatch.setattr(service.settings, "max_questions", 12)
    monkeypatch.setattr(service, "_load_prompt", lambda: "test prompt")
    return service


def test_start_interview(interview_service):
    session = interview_service.start_interview("Operations", "Analyst")

    assert session.status == "active"
    assert session.questions_asked == 1
    assert len(session.messages) == 1
    assert session.messages[0].role == "model"
    assert "გამარჯობა" in session.messages[0].text


def test_handle_answer_continues(interview_service, monkeypatch):
    session = InterviewSession(
        id="continue",
        department="Operations",
        position="Analyst",
        messages=[Message(role="model", text="Question")],
        questions_asked=1,
    )
    step = TurnResult(
        covered_topics=[Topic.TASKS, Topic.FREQUENCY],
        next_question="Follow-up question?",
    )
    monkeypatch.setattr(interview_service, "generate_json", lambda **kwargs: step)

    result = interview_service.handle_answer(session, "Answer")

    assert result.finished is False
    assert result.questions_asked == 2


def test_handle_answer_finishes_on_all_topics(interview_service, monkeypatch):
    session = InterviewSession(
        id="all-topics",
        department="Operations",
        position="Analyst",
        questions_asked=5,
    )
    step = TurnResult(
        covered_topics=list(Topic),
        next_question="Closing phrase.",
    )
    monkeypatch.setattr(interview_service, "generate_json", lambda **kwargs: step)

    result = interview_service.handle_answer(session, "Answer")

    assert result.finished is True
    assert session.status == "review"


def test_handle_answer_finishes_on_max_questions(interview_service, monkeypatch):
    session = InterviewSession(
        id="max-questions",
        department="Operations",
        position="Analyst",
        questions_asked=12,
    )
    step = TurnResult(
        covered_topics=[Topic.TASKS],
        next_question="Follow-up question?",
    )
    monkeypatch.setattr(interview_service, "generate_json", lambda **kwargs: step)

    result = interview_service.handle_answer(session, "Answer")

    assert result.finished is True
