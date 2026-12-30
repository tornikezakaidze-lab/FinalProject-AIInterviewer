import uuid
from pathlib import Path

from app.config import settings
from app.llm import generate_json
from app.schemas import InterviewSession, Message, Topic, TurnResponse, TurnResult
from app.storage.store import store


def _load_prompt() -> str:
    return Path("app/prompts/interviewer.txt").read_text(encoding="utf-8")


def _build_contents(session: InterviewSession) -> str:
    covered_topics = ", ".join(
        topic.value for topic in Topic if topic in session.topics_covered
    ) or "ჯერ არცერთი"

    history = []
    for message in session.messages:
        if message.role == "user":
            history.append(f"თანამშრომლის პასუხი: <პასუხი>{message.text}</პასუხი>")
        else:
            history.append(f"ინტერვიუერის შეტყობინება: {message.text}")

    conversation_history = "\n".join(history) or "საუბარი ჯერ არ დაწყებულა."
    return (
        f"დეპარტამენტი: {session.department}\n"
        f"პოზიცია: {session.position}\n"
        f"დასმული კითხვების რაოდენობა: {session.questions_asked}\n"
        f"დაფარული თემები: {covered_topics}\n"
        f"საუბრის ისტორია:\n{conversation_history}"
    )


def start_interview(department: str, position: str) -> InterviewSession:
    session = InterviewSession(
        id=str(uuid.uuid4()),
        department=department,
        position=position,
        status="active",
    )
    opening_question = (
        f"გამარჯობა! მე ვარ Aldagi-ის AI ინტერვიუერი. ეს საუბარი არ არის KPI-ების "
        f"ან საქმიანობის შეფასება. სახელსა და სხვა პირად საიდენტიფიკაციო მონაცემებს "
        f"არ გეკითხებით — ინახება მხოლოდ თქვენი დეპარტამენტი, პოზიცია და პასუხები "
        f"სამუშაო პროცესების შესახებ (გაითვალისწინეთ, რომ მცირე გუნდის შემთხვევაში "
        f"დეპარტამენტისა და პოზიციის კომბინაციამ შესაძლოა ირიბად მიუთითოს როლზე). "
        f"დავიწყოთ: თქვენს პოზიციაზე ({department} — {position}) რომელი ძირითადი "
        f"ამოცანების შესრულება გიწევთ ყოველდღიურად?"
    )
    session.messages.append(Message(role="model", text=opening_question))
    session.questions_asked = 1
    store.save_session(session)
    return session


def handle_answer(session: InterviewSession, answer: str) -> TurnResponse:
    session.messages.append(Message(role="user", text=answer))
    step = generate_json(
        system=_load_prompt(),
        contents=_build_contents(session),
        schema=TurnResult,
    )
    session.topics_covered.update(step.covered_topics)

    if session.questions_asked >= settings.max_questions or (
        session.questions_asked >= settings.min_questions
        and set(Topic).issubset(session.topics_covered)
    ):
        session.status = "review"
        store.save_session(session)
        return TurnResponse(
            finished=True,
            question=None,
            questions_asked=session.questions_asked,
            topics_covered=list(session.topics_covered),
        )

    session.messages.append(Message(role="model", text=step.next_question))
    session.questions_asked += 1
    store.save_session(session)
    return TurnResponse(
        finished=False,
        question=step.next_question,
        questions_asked=session.questions_asked,
        topics_covered=list(session.topics_covered),
    )