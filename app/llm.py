import logging
from typing import TypeVar

from google import genai
from google.genai import types
from pydantic import BaseModel, ValidationError


logger = logging.getLogger(__name__)

T = TypeVar("T", bound=BaseModel)


class LLMError(Exception):
    pass


_client: genai.Client | None = None


def get_client() -> genai.Client:
    global _client

    if _client is None:
        from app.config import settings

        _client = genai.Client(
            vertexai=True,
            project=settings.gcp_project,
            location=settings.gcp_location,
        )
    return _client


def generate_json(
    system: str,
    contents: str | list,
    schema: type[T],
    retries: int = 2,
    temperature: float = 0.2,
) -> T:
    from app.config import settings

    client = get_client()
    config = types.GenerateContentConfig(
        system_instruction=system,
        temperature=temperature,
        response_mime_type="application/json",
        response_schema=schema,
    )
    last_exception: Exception | None = None

    for attempt in range(retries + 1):
        try:
            response = client.models.generate_content(
                model=settings.model_name,
                contents=contents,
                config=config,
            )
            if response.usage_metadata:
                logger.info(
                    "Gemini token usage: prompt=%s, candidates=%s",
                    response.usage_metadata.prompt_token_count,
                    response.usage_metadata.candidates_token_count,
                )
            return schema.model_validate_json(response.text)
        except ValidationError as exc:
            last_exception = exc
            logger.warning(
                "Gemini response validation failed on attempt %d/%d: %s",
                attempt + 1,
                retries + 1,
                exc,
            )
        except Exception as exc:
            last_exception = exc
            logger.warning(
                "Gemini request failed on attempt %d/%d: %s",
                attempt + 1,
                retries + 1,
                exc,
            )

    raise LLMError(
        f"Gemini-ის მოთხოვნა ვერ შესრულდა ყველა მცდელობის შემდეგ: {last_exception}"
    ) from last_exception