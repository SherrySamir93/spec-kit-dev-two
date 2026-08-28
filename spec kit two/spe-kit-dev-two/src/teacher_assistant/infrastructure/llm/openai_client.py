"""OpenAI API client — the only module permitted to import the openai SDK."""

from collections.abc import Iterator
from typing import TypeVar

import openai
from langsmith import traceable
from pydantic import BaseModel

from teacher_assistant.domain.exceptions import LLMCallError
from teacher_assistant.infrastructure.config.settings import Settings

T = TypeVar("T", bound=BaseModel)


class OpenAIClient:
    """Wraps the OpenAI SDK; exposes standard, streaming, and structured completion."""

    def __init__(self, settings: Settings) -> None:
        """Initialise the underlying SDK client from Settings."""
        self._client = openai.OpenAI(api_key=settings.openai_api_key)
        self._settings = settings
        self._last_usage: openai.types.CompletionUsage | None = None

    @traceable(name="openai-complete")
    def complete(
        self,
        messages: list[dict],
        temperature: float | None = None,
        max_tokens: int | None = None,
        top_p: float | None = None,
    ) -> str:
        """Return the first completion choice as a string.

        Parameter overrides take precedence over Settings defaults when provided.
        Updates internal token usage state after each successful call.
        """
        kwargs: dict = {
            "model": self._settings.openai_model,
            "messages": messages,
            "temperature": temperature if temperature is not None else self._settings.openai_temperature,
            "max_tokens": max_tokens if max_tokens is not None else self._settings.openai_max_tokens,
        }
        if top_p is not None:
            kwargs["top_p"] = top_p
        try:
            response = self._client.chat.completions.create(**kwargs)
            self._last_usage = response.usage
            return response.choices[0].message.content
        except openai.APIError as exc:
            raise LLMCallError(str(exc)) from exc

    @traceable(name="openai-stream")
    def stream_complete(
        self,
        messages: list[dict],
        temperature: float | None = None,
    ) -> Iterator[str]:
        """Yield non-empty text fragments as they arrive from the stream.

        Empty delta chunks are silently skipped.
        Does not update token usage state.
        """
        try:
            stream = self._client.chat.completions.create(
                model=self._settings.openai_model,
                messages=messages,
                temperature=temperature if temperature is not None else self._settings.openai_temperature,
                stream=True,
            )
            for chunk in stream:
                if chunk.choices and chunk.choices[0].delta.content is not None:
                    yield chunk.choices[0].delta.content
        except openai.APIError as exc:
            raise LLMCallError(str(exc)) from exc

    @traceable(name="openai-structured")
    def complete_structured(
        self,
        messages: list[dict],
        response_model: type[T],
    ) -> T:
        """Return a schema-validated response object with directly accessible fields.

        Raises LLMCallError if the API call fails or parsing returns None.
        """
        try:
            response = self._client.beta.chat.completions.parse(
                model=self._settings.openai_model,
                messages=messages,
                response_format=response_model,
            )
            self._last_usage = response.usage
            parsed = response.choices[0].message.parsed
            if parsed is None:
                raise LLMCallError("Structured output parsing returned None")
            return parsed
        except openai.APIError as exc:
            raise LLMCallError(str(exc)) from exc

    def last_token_count(self) -> int:
        """Return total tokens from the last complete() call, or 0 before any call."""
        return self._last_usage.total_tokens if self._last_usage is not None else 0
