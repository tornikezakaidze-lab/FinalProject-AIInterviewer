from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeoutError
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


def _call_model(
    client: genai.Client,
    model_name: str,
    contents: str | list,
    config: types.GenerateContentConfig,
):
    return client.models.generate_content(
        model=model_name,
        contents=contents,
        config=config,
    )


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

    models_to_try = [settings.model_name]
    if (
        settings.fallback_model_name
        and settings.fallback_model_name != settings.model_name
    ):
        models_to_try.append(settings.fallback_model_name)

    last_exception: Exception | None = None

    for model_name in models_to_try:
        for attempt in range(retries + 1):
            try:
                with ThreadPoolExecutor(max_workers=1) as executor:
                    future = executor.submit(
                        _call_model, client, model_name, contents, config
                    )
                    response = future.result(timeout=settings.llm_timeout_seconds)

                if response.usage_metadata:
                    logger.info(
                        "Gemini [%s] token usage: prompt=%s, candidates=%s",
                        model_name,
                        response.usage_metadata.prompt_token_count,
                        response.usage_metadata.candidates_token_count,
                    )
                return schema.model_validate_json(response.text)

            except FuturesTimeoutError as exc:
                last_exception = exc
                logger.warning(
                    "Gemini [%s] timed out after %.1fs on attempt %d/%d",
                    model_name,
                    settings.llm_timeout_seconds,
                    attempt + 1,
                    retries + 1,
                )
                # ტაიმაუტზე აღარ ველოდებით იგივე მოდელს — ეგრევე გადავდივართ fallback-ზე
                break

            except ValidationError as exc:
                last_exception = exc
                logger.warning(
                    "Gemini [%s] response validation failed on attempt %d/%d: %s",
                    model_name,
                    attempt + 1,
                    retries + 1,
                    exc,
                )

            except Exception as exc:
                last_exception = exc
                logger.warning(
                    "Gemini [%s] request failed on attempt %d/%d: %s",
                    model_name,
                    attempt + 1,
                    retries + 1,
                    exc,
                )

        if model_name != models_to_try[-1]:
            logger.warning(
                "Switching from '%s' to fallback model '%s'...",
                model_name,
                models_to_try[-1],
            )

    raise LLMError(
        f"Gemini-ის მოთხოვნა ვერ შესრულდა ყველა მცდელობის შემდეგ: {last_exception}"
    ) from last_exception