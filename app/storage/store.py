import json
from pathlib import Path

from app.schemas import InterviewSession


DATA_DIR = Path("data/sessions")


class SessionStore:
    """Local persistence boundary for interview sessions."""

    def __init__(self) -> None:
        DATA_DIR.mkdir(parents=True, exist_ok=True)

    def save_session(self, session: InterviewSession) -> None:
        session_path = DATA_DIR / f"{session.id}.json"
        session_path.write_text(
            session.model_dump_json(indent=2),
            encoding="utf-8",
        )

    def get_session(self, session_id: str) -> InterviewSession | None:
        session_path = DATA_DIR / f"{session_id}.json"
        if not session_path.exists():
            return None

        return InterviewSession.model_validate_json(
            session_path.read_text(encoding="utf-8")
        )

    def list_sessions(self) -> list[InterviewSession]:
        sessions = [
            InterviewSession.model_validate(
                json.loads(session_path.read_text(encoding="utf-8"))
            )
            for session_path in DATA_DIR.glob("*.json")
        ]
        return sorted(sessions, key=lambda session: session.created_at, reverse=True)


store = SessionStore()