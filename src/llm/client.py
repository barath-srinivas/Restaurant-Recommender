"""LLM client abstraction and Groq implementation."""

from __future__ import annotations

import logging
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any

from groq import Groq

from src.config import settings

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ChatMessage:
    role: str
    content: str


class LLMClient(ABC):
    @abstractmethod
    def complete(self, messages: list[ChatMessage]) -> str:
        """Return assistant text content from the model."""


class GroqClient(LLMClient):
    """Groq chat completions via the official groq SDK (not OpenAI)."""

    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
        temperature: float | None = None,
        timeout_seconds: int | None = None,
        max_retries: int = 2,
    ) -> None:
        self._api_key = (api_key if api_key is not None else settings.groq_api_key).strip()
        self._model = model or settings.groq_model
        self._temperature = temperature if temperature is not None else settings.llm_temperature
        self._timeout = timeout_seconds or settings.llm_timeout_seconds
        self._max_retries = max_retries

        if not self._api_key:
            raise ValueError(
                "GROQ_API_KEY is not set. Add it to .env (see .env.example)."
            )

        self._client = Groq(api_key=self._api_key, timeout=float(self._timeout))

    @property
    def model_name(self) -> str:
        return self._model

    def complete(self, messages: list[ChatMessage]) -> str:
        payload: list[dict[str, str]] = [
            {"role": m.role, "content": m.content} for m in messages
        ]
        last_error: Exception | None = None

        for attempt in range(self._max_retries + 1):
            try:
                response = self._client.chat.completions.create(
                    model=self._model,
                    messages=payload,  # type: ignore[arg-type]
                    temperature=self._temperature,
                )
                content = response.choices[0].message.content
                if not content or not content.strip():
                    raise ValueError("Groq returned empty content")
                return content.strip()
            except Exception as exc:
                last_error = exc
                if attempt < self._max_retries and _is_retryable(exc):
                    delay = 2**attempt
                    logger.warning(
                        "Groq request failed (attempt %d/%d): %s; retrying in %ss",
                        attempt + 1,
                        self._max_retries + 1,
                        exc,
                        delay,
                    )
                    time.sleep(delay)
                    continue
                raise

        raise RuntimeError(f"Groq request failed: {last_error}") from last_error


def _is_retryable(exc: Exception) -> bool:
    name = type(exc).__name__.lower()
    if "rate" in name or "timeout" in name or "connection" in name:
        return True
    status = getattr(exc, "status_code", None)
    if status is not None and int(status) in {429, 500, 502, 503, 504}:
        return True
    return False


def build_groq_client(**kwargs: Any) -> GroqClient:
    return GroqClient(**kwargs)
