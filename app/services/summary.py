from pathlib import Path

from app.llm import generate_json
from app.schemas import InterviewSession, InterviewSummary
from app.storage.store import store


def _load_summary_prompt() -> str:
    return Path("app/prompts/summary.txt").read_text(encoding="utf-8")


def _format_transcript(session: InterviewSession) -> str:
    lines = [
        f"დეპარტამენტი: {session.department}",
        f"პოზიცია: {session.position}",
    ]
    for message in session.messages:
        speaker = "ინტერვიუერი" if message.role == "model" else "თანამშრომელი"
        lines.append(f"{speaker}: {message.text}")

    transcript = "\n".join(lines)
    return f"<დიალოგი>\n{transcript}\n</დიალოგი>"


def generate_summary(session: InterviewSession) -> InterviewSummary:
    summary = generate_json(
        system=_load_summary_prompt(),
        contents=_format_transcript(session),
        schema=InterviewSummary,
        temperature=0.1,
    )
    session.status = "done"
    store.save_session(session)
    return summary