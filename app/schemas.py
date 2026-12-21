from datetime import datetime, timezone
from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field


class Topic(str, Enum):
    TASKS = "ამოცანები"
    FREQUENCY = "სიხშირე"
    TIME = "დრო"
    SYSTEMS = "სისტემები"
    PROBLEMS = "პრობლემები"
    ROUTINE = "რუტინა"


class Message(BaseModel):
    role: Literal["user", "model"]
    text: str
    at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class InterviewSession(BaseModel):
    id: str
    department: str
    position: str
    status: Literal["active", "review", "done"] = "active"
    messages: list[Message] = Field(default_factory=list)
    questions_asked: int = 0
    topics_covered: set[Topic] = Field(default_factory=set)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class TurnResult(BaseModel):
    covered_topics: list[Topic] = Field(
        description="ჩამოთვალეთ ამ დრომდე მთელი საუბრის განმავლობაში განხილული ყველა თემა."
    )
    next_question: str = Field(
        description=(
            "დასვით ერთი მკაფიო შემდგომი კითხვა ქართულად, ან თუ ექვსივე თემა "
            "დაფარულია, დაწერეთ მოკლე დასკვნითი ფრაზა."
        )
    )


class StartRequest(BaseModel):
    department: str = Field(min_length=1, max_length=100)
    position: str = Field(min_length=1, max_length=100)


class StartResponse(BaseModel):
    session_id: str
    question: str


class AnswerRequest(BaseModel):
    answer: str = Field(min_length=1, max_length=2000)


class TurnResponse(BaseModel):
    finished: bool
    question: str | None = None
    questions_asked: int
    topics_covered: list[Topic]


class InterviewSummary(BaseModel):
    department: str
    position: str
    routine_tasks: list[str] = Field(
        description="ყოველდღიური ან განმეორებადი რუტინული ამოცანების სია"
    )
    frequency_and_time: str = Field(
        description="რა სიხშირით სრულდება და რამდენი დრო იხარჯება"
    )
    systems_used: list[str] = Field(
        description="გამოყენებული სისტემები, პროგრამები და ფაილის ფორმატები (მაგ. Excel, CRM, ელფოსტა)"
    )
    problems_and_bottlenecks: list[str] = Field(
        description="გამოვლენილი პრობლემები, შეფერხებები და ადამიანური შეცდომის რისკები"
    )
    automation_candidates: list[str] = Field(
        description="პროცესები, რომელთა AI-ით ავტომატიზაციაც ყველაზე პრიორიტეტულია"
    )
    overall_summary: str = Field(
        description="მოკლე, ნეიტრალური და პროფესიონალური შეჯამება ქართულ ენაზე (2-4 წინადადება)"
    )