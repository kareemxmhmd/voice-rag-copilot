"""Speech-to-Text (STT) module using Google Gemini Multimodal Audio API.

Transcribes audio from file paths or in-memory byte streams into text with
native support for Arabic, English, and code-switching dialects.
"""

from pathlib import Path
import time
from typing import Any, Dict, Optional, Union
from google.genai import types

from src.config import settings
from src.gemini_client import generate_with_retry, get_gemini_client

# Common audio extensions to MIME types
MIME_MAP = {
    ".wav": "audio/wav",
    ".mp3": "audio/mp3",
    ".m4a": "audio/m4a",
    ".ogg": "audio/ogg",
    ".webm": "audio/webm",
    ".aac": "audio/aac",
    ".flac": "audio/flac",
}

STT_TRANSCRIPTION_PROMPT = (
    "Transcribe the spoken audio verbatim in the exact language, dialect, and words spoken. "
    "If the speaker uses a mix of Arabic and English (code-switching), preserve both languages faithfully. "
    "Do NOT translate, summarize, or add quotes. Output ONLY the transcribed text."
)


def normalize_audio_mime_type(
    mime_type: Optional[str],
    filename: Optional[str] = None,
) -> str:
    """Normalize uploaded audio MIME type (strip codec params and infer from filename)."""
    cleaned = (mime_type or "").split(";")[0].strip().lower()
    if cleaned and cleaned != "application/octet-stream":
        if cleaned == "audio/mpeg":
            return "audio/mp3"
        return cleaned

    if filename:
        ext = Path(filename).suffix.lower()
        if ext in MIME_MAP:
            return MIME_MAP[ext]

    return "audio/wav"


class GeminiAudioSTT:
    """Transcribes spoken audio using Gemini's native audio understanding API."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model_name: Optional[str] = None,
    ):
        self.model_name = model_name or settings.gemini_model
        self.client = get_gemini_client(api_key)

    def transcribe(
        self,
        audio_source: Union[str, Path, bytes],
        mime_type: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Transcribe an audio file or bytes stream.

        Args:
            audio_source: Path to audio file or raw bytes.
            mime_type: Audio MIME type (e.g. 'audio/wav', 'audio/mp3'). Inferred if path is given.

        Returns:
            Dict containing 'text', 'stt_ms', 'mime_type', and 'size_bytes'.
        """
        # Determine bytes and mime_type
        if isinstance(audio_source, (str, Path)):
            audio_path = Path(audio_source)
            if not audio_path.exists():
                raise FileNotFoundError(f"Audio file not found: {audio_path}")
            audio_bytes = audio_path.read_bytes()
            target_mime = normalize_audio_mime_type(mime_type, filename=audio_path.name)
        elif isinstance(audio_source, bytes):
            audio_bytes = audio_source
            target_mime = normalize_audio_mime_type(mime_type)
        else:
            raise TypeError("audio_source must be a file path (str/Path) or bytes")

        t0 = time.perf_counter()

        audio_part = types.Part.from_bytes(
            data=audio_bytes,
            mime_type=target_mime,
        )

        response = generate_with_retry(
            client=self.client,
            contents=[audio_part, STT_TRANSCRIPTION_PROMPT],
            model_name=self.model_name,
            config=types.GenerateContentConfig(temperature=0.0),
        )

        stt_ms = round((time.perf_counter() - t0) * 1000, 2)
        transcribed_text = (response.text or "").strip()

        return {
            "text": transcribed_text,
            "stt_ms": stt_ms,
            "mime_type": target_mime,
            "size_bytes": len(audio_bytes),
        }


# Convenience function
def transcribe_audio(
    audio_source: Union[str, Path, bytes],
    mime_type: Optional[str] = None,
) -> Dict[str, Any]:
    """Helper to instantiate GeminiAudioSTT and transcribe in one call."""
    stt = GeminiAudioSTT()
    return stt.transcribe(audio_source, mime_type=mime_type)
