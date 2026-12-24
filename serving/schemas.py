"""Pydantic schemas for the Voice RAG Copilot REST API."""

from typing import List, Optional
from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """Health check response schema."""

    status: str = Field(default="ok", examples=["ok"])
    app_name: str = Field(default="UK Consumer Rights Voice Assistant")
    version: str = Field(default="0.1.0")
    environment: str = Field(default="development")
    collection_name: str = Field(default="consumer_rights_knowledge_base")
    vector_count: int = Field(default=0)


class VoiceQueryResponse(BaseModel):
    """Response returned by the voice RAG endpoint."""

    query: str = Field(description="Transcribed user voice query")
    answer: str = Field(description="Voice-ready answer grounded in official GOV.UK guidance")
    sources: List[str] = Field(default_factory=list, description="Referenced GOV.UK documents")
    audio_base64: Optional[str] = Field(
        default=None,
        description="Base64-encoded MP3 audio reply for playback in client apps",
    )
    audio_format: Optional[str] = Field(default="audio/mp3", description="Audio MIME type")
    voice: Optional[str] = Field(default=None, description="Neural TTS voice used")
