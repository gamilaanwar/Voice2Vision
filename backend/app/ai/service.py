"""
Centralized AI service. This is the ONLY place in the codebase that talks to the
LLM provider directly. Swapping models/providers means editing this file (and
AI_MODEL / AI_API_KEY in .env) — nothing else in the app should need to change.
"""
import json
import logging
from typing import Type, TypeVar

from openai import OpenAI
from pydantic import BaseModel, ValidationError

from app.config import get_settings

logger = logging.getLogger("voice2vision.ai")

T = TypeVar("T", bound=BaseModel)


class AIServiceError(Exception):
    """Raised when the AI provider fails or returns unusable output after retries."""


def _get_client() -> OpenAI:
    settings = get_settings()
    if not settings.ai_api_key:
        raise AIServiceError(
            "AI_API_KEY is not configured. Set it in backend/.env to enable meeting analysis."
        )
    if settings.ai_base_url:
        return OpenAI(api_key=settings.ai_api_key, base_url=settings.ai_base_url)
    return OpenAI(api_key=settings.ai_api_key)


def _extract_json(text: str) -> dict:
    text = text.strip()
    if text.startswith("```"):
        text = text.strip("`")
        if text.lower().startswith("json"):
            text = text[4:]
    text = text.strip()
    # Fallback: find the first '{' and last '}' in case the model added stray text.
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        text = text[start : end + 1]
    return json.loads(text)


def call_structured(system_prompt: str, user_prompt: str, schema: Type[T], max_retries: int = 2) -> T:
    """
    Calls the AI model and validates its response against `schema`.
    Retries on invalid JSON / schema mismatch, feeding the actual validation
    error back to the model so it can self-correct, before raising AIServiceError.
    """
    client = _get_client()
    model = get_settings().ai_model
    last_error: Exception | None = None

    prompt = user_prompt
    for attempt in range(max_retries + 1):
        try:
            response = client.chat.completions.create(
                model=model,
                max_tokens=16384,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt},
                ],
            )
            choice = response.choices[0]
            raw_text = choice.message.content or ""
            if choice.finish_reason == "length":
                raise json.JSONDecodeError(
                    "Response was truncated: it hit the max_tokens limit before finishing", raw_text, len(raw_text)
                )
            data = _extract_json(raw_text)
            return schema.model_validate(data)
        except json.JSONDecodeError as e:
            last_error = e
            truncated = getattr(e, "msg", "").startswith("Response was truncated")
            logger.warning("AI output was not valid JSON on attempt %s: %s", attempt + 1, e)
            if truncated:
                prompt = (
                    user_prompt
                    + "\n\nIMPORTANT: Your previous response was cut off before finishing — it was too long. "
                    "This time, be significantly more concise: shorten evidence quotes to a few words each, "
                    "keep descriptions to one short sentence, and avoid any redundant text, so the FULL JSON "
                    "object fits and is complete. Return ONLY that JSON object, with no markdown fences."
                )
            else:
                prompt = (
                    user_prompt
                    + "\n\nIMPORTANT: Your previous response was not valid JSON. Return ONLY a "
                    "single valid JSON object this time, with no markdown fences and no extra text."
                )
            continue
        except ValidationError as e:
            last_error = e
            logger.warning("AI structured output failed schema validation on attempt %s: %s", attempt + 1, e)
            prompt = (
                user_prompt
                + "\n\nIMPORTANT: Your previous response was valid JSON but did not match the "
                "required schema. Fix EXACTLY these validation errors and return the full JSON "
                f"object again:\n{e}"
            )
            continue
        except Exception as e:  # noqa: BLE001 - surface provider errors clearly
            last_error = e
            logger.error("AI provider call failed: %s", e)
            raise AIServiceError(f"AI provider request failed: {e}") from e

    raise AIServiceError(
        f"AI model returned invalid structured output after {max_retries + 1} attempts: {last_error}"
    )
