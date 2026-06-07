"""
OpenAI API chat backend for Jarvis.

This module is intentionally small: it gives Jarvis an async function with the
same shape as the current Codex handler, without wiring it into runtime yet.
"""

import asyncio
from typing import Any

from openai import OpenAI

from config import Config


class OpenAIChatError(Exception):
    pass


LANGUAGE_NAMES = {
    "it": "Italian",
    "en": "English",
    "de": "German",
}


def _language_name(language: str) -> str:
    return LANGUAGE_NAMES.get(language.lower(), language)


def _client() -> OpenAI:
    if not Config.OPENAI_API_KEY:
        raise OpenAIChatError("Missing OPENAI_API_KEY in backend/.env")

    return OpenAI(
        api_key=Config.OPENAI_API_KEY,
        timeout=Config.JARVIS_OPENAI_TIMEOUT_SECONDS,
    )


def _run_openai_chat(prompt: str, language: str = "de") -> str:
    language_guidance = (
        f"Use this language: {_language_name(language)}."
        if language
        else "Use the language requested by the user prompt, or German if unspecified."
    )
    instructions = (
        "You are Jarvis, a concise personal assistant. "
        "Answer in plain text. "
        f"{language_guidance}"
    )

    response = _client().responses.create(
        model=Config.JARVIS_OPENAI_MODEL,
        instructions=instructions,
        input=prompt,
    )

    output_text = _extract_output_text(response).strip()
    if not output_text:
        raise OpenAIChatError("OpenAI returned an empty response.")

    return output_text


async def run_openai_chat(prompt: str, language: str = "de") -> str:
    try:
        return await asyncio.to_thread(_run_openai_chat, prompt, language)
    except OpenAIChatError:
        raise
    except Exception as exc:
        raise OpenAIChatError(str(exc)) from exc


def _extract_output_text(response: Any) -> str:
    output_text = getattr(response, "output_text", None)
    if output_text:
        return output_text

    chunks = []
    for output_item in getattr(response, "output", []) or []:
        for content_item in getattr(output_item, "content", []) or []:
            text = getattr(content_item, "text", None)
            if text:
                chunks.append(text)

    return "\n".join(chunks)
