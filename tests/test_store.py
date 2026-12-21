from datetime import datetime, timezone
from pathlib import Path

import pytest

import app.storage.store as store_module
from app.schemas import InterviewSession


@pytest.fixture
def session_store(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> store_module.SessionStore:
    monkeypatch.setattr(store_module, "DATA_DIR", tmp_path)
    return store_module.SessionStore()


def test_save_and_get_session(session_store: store_module.SessionStore) -> None:
    session = InterviewSession(
        id="session-1",
        department="Operations",
        position="Analyst",
        status="active",
    )

    session_store.save_session(session)
    loaded = session_store.get_session(session.id)

    assert loaded is not None
    assert loaded.id == session.id
    assert loaded.department == session.department
    assert loaded.position == session.position
    assert loaded.status == session.status


def test_get_missing_session_returns_none(
    session_store: store_module.SessionStore,
) -> None:
    assert session_store.get_session("non-existent") is None


def test_list_sessions_sorted(session_store: store_module.SessionStore) -> None:
    older = InterviewSession(
        id="older",
        department="Operations",
        position="Analyst",
        created_at=datetime(2024, 1, 1, tzinfo=timezone.utc),
    )
    newer = InterviewSession(
        id="newer",
        department="Operations",
        position="Analyst",
        created_at=datetime(2024, 1, 2, tzinfo=timezone.utc),
    )
    session_store.save_session(older)
    session_store.save_session(newer)

    assert [session.id for session in session_store.list_sessions()] == [
        "newer",
        "older",
    ]