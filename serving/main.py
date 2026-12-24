"""Simple FastAPI REST service for Voice RAG Copilot.

API-only entrypoint ready to integrate with any web, mobile, or bot application:
- GET  /health    -> Service & vector store readiness
- POST /ask-voice -> Upload audio, get transcript, RAG answer, sources, and MP3 reply
"""

import base64
from contextlib import asynccontextmanager
from typing import Optional
from fastapi import FastAPI, File, Form, HTTPException, UploadFile, status
from fastapi.concurrency import run_in_threadpool
from fastapi.middleware.cors import CORSMiddleware

from serving.schemas import HealthResponse, VoiceQueryResponse
from src.config import settings
from src.pipeline import get_pipeline
from src.voice.stt import normalize_audio_mime_type

MAX_AUDIO_BYTES = 25 * 1024 * 1024  # 25 MB upload limit


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Warm up the Voice RAG pipeline on startup."""
    print("--> Initializing Voice RAG Pipeline...")
    get_pipeline()
    print("--> Voice RAG Copilot API is ready.")
    yield
    print("--> Shutting down Voice RAG Copilot API.")


app = FastAPI(
    title="UK Consumer Rights Voice Assistant API",
    description="Voice-In / Voice-Out RAG API grounded in official UK consumer-rights guidance (GOV.UK, OGL v3.0).",
    version="0.1.0",
    lifespan=lifespan,
)

# Open CORS for easy integration with external web/mobile apps
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", tags=["General"])
async def root():
    """API overview and available endpoints."""
    return {
        "message": "UK Consumer Rights Voice Assistant API",
        "docs_url": "/docs",
        "health_url": "/health",
        "voice_endpoint": "/ask-voice",
    }


@app.get("/health", response_model=HealthResponse, tags=["General"])
async def health_check():
    """Return service health status and indexed knowledge base chunk count."""
    try:
        pipeline = get_pipeline()
        vector_count = await run_in_threadpool(pipeline.generator.retriever.collection.count)
        return HealthResponse(
            status="ok",
            app_name="UK Consumer Rights Voice Assistant",
            version="0.1.0",
            environment=settings.app_env,
            collection_name=settings.collection_name,
            vector_count=vector_count,
        )
    except Exception as exc:
        return HealthResponse(
            status=f"degraded: {exc}",
            app_name="UK Consumer Rights Voice Assistant",
            version="0.1.0",
            environment=settings.app_env,
            collection_name=settings.collection_name,
            vector_count=0,
        )


@app.post("/ask-voice", response_model=VoiceQueryResponse, tags=["Voice"])
async def ask_voice(
    file: UploadFile = File(..., description="Audio recording (WAV, MP3, WebM, OGG, M4A)"),
    return_audio: bool = Form(True, description="Whether to return synthesized MP3 audio"),
    top_k: int = Form(3, ge=1, le=10, description="Number of knowledge base chunks to retrieve"),
    voice: Optional[str] = Form(None, description="Optional TTS voice override"),
):
    """Process an uploaded voice recording (STT -> RAG -> TTS) and return text + audio."""
    try:
        audio_bytes = await file.read()
        if not audio_bytes:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Uploaded audio file is empty.",
            )
        if len(audio_bytes) > MAX_AUDIO_BYTES:
            raise HTTPException(
                status_code=status.HTTP_413_CONTENT_TOO_LARGE,
                detail="Uploaded audio file exceeds the 25 MB limit.",
            )

        mime_type = normalize_audio_mime_type(file.content_type, file.filename)

        pipeline = get_pipeline()
        res = await run_in_threadpool(
            pipeline.process_voice,
            audio_input=audio_bytes,
            mime_type=mime_type,
            return_audio=return_audio,
            top_k=top_k,
            voice=voice,
        )

        audio_b64 = None
        if res.get("audio_bytes"):
            audio_b64 = base64.b64encode(res["audio_bytes"]).decode("utf-8")

        return VoiceQueryResponse(
            query=res["query"],
            answer=res["answer"],
            sources=res["sources"],
            audio_base64=audio_b64,
            audio_format=res.get("audio_format") or "audio/mp3",
            voice=res.get("voice"),
        )
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing voice input: {exc}",
        )
