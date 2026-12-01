"""Shared Google Gemini client and retry helper for Voice RAG Copilot."""

import time
from typing import Any, List, Optional
from google import genai
from google.genai import types

from src.config import resolve_gemini_api_key, settings

FALLBACK_MODELS = ("gemini-3.8-flash", "gemini-3.5-flash-lite")


def get_gemini_client(api_key: Optional[str] = None) -> genai.Client:
    """Create a Gemini client using the provided key or environment configuration."""
    resolved_key = resolve_gemini_api_key(api_key)
    return genai.Client(api_key=resolved_key)


def generate_with_retry(
    client: genai.Client,
    contents: Any,
    model_name: Optional[str] = None,
    config: Optional[types.GenerateContentConfig] = None,
    max_attempts: int = 3,
) -> Any:
    """Call Gemini generate_content with simple retry and model fallback."""
    primary = model_name or settings.gemini_model
    models_to_try: List[str] = [primary]
    for fallback in FALLBACK_MODELS:
        if fallback not in models_to_try:
            models_to_try.append(fallback)

    last_error: Optional[Exception] = None
    for candidate_model in models_to_try:
        for attempt in range(max_attempts):
            try:
                return client.models.generate_content(
                    model=candidate_model,
                    contents=contents,
                    config=config,
                )
            except Exception as exc:
                last_error = exc
                if attempt < max_attempts - 1:
                    time.sleep(1.0 * (attempt + 1))

    raise last_error or RuntimeError("Gemini generation failed without an explicit exception.")
