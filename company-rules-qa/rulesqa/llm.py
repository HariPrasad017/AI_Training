"""Minimal client for any OpenAI-compatible chat API (Gemini, Groq, OpenAI, Ollama)."""
import json
import os

import openai

DEFAULT_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
DEFAULT_MODEL = "gemini-3.8-flash"


class LLMError(Exception):
    """An API or response problem, worded for the end user."""


def parse_json(text: str) -> dict:
    """Accept bare JSON or JSON wrapped in prose / code fences."""
    start, end = text.find("{"), text.rfind("}")
    try:
        value = json.loads(text[start:end + 1])
    except ValueError as exc:
        raise LLMError("The model returned an unreadable response. Please try again.") from exc
    if not isinstance(value, dict):
        raise LLMError("The model returned an unreadable response. Please try again.")
    return value


def make_llm(api_key: str | None = None):
    """Return a function (system, user) -> dict."""
    api_key = api_key or os.getenv("LLM_API_KEY")
    if not api_key:
        raise LLMError("No API key. Set LLM_API_KEY in .env or enter it in the sidebar.")
    model = os.getenv("LLM_MODEL") or DEFAULT_MODEL
    client = openai.OpenAI(api_key=api_key, timeout=60, max_retries=2,
                           base_url=os.getenv("LLM_BASE_URL") or DEFAULT_BASE_URL)

    def call(system: str, user: str) -> dict:
        request = dict(model=model, messages=[{"role": "system", "content": system},
                                              {"role": "user", "content": user}])
        try:
            try:
                reply = client.chat.completions.create(
                    **request, response_format={"type": "json_object"})
            except openai.BadRequestError:      # provider without JSON mode
                reply = client.chat.completions.create(**request)
        except openai.AuthenticationError as exc:
            raise LLMError("The API key was rejected. Check LLM_API_KEY.") from exc
        except openai.RateLimitError as exc:
            raise LLMError("Rate limit or quota reached. Wait a moment and retry.") from exc
        except openai.NotFoundError as exc:
            raise LLMError(f"Model '{model}' was not found. Check LLM_MODEL.") from exc
        except openai.APIConnectionError as exc:
            raise LLMError("Could not reach the model service. Check your connection "
                           "and LLM_BASE_URL.") from exc
        except openai.APIError as exc:
            raise LLMError(f"Model service error: {exc.__class__.__name__}.") from exc
        if not reply.choices or not reply.choices[0].message.content:
            raise LLMError("The model returned an empty response.")
        return parse_json(reply.choices[0].message.content)

    return call
