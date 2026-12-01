"""Unit and integration tests for the Voice RAG Copilot FastAPI service."""

import base64
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

# Ensure project root is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from fastapi.testclient import TestClient
from src.api.main import app

client = TestClient(app)


def test_root_endpoint():
    """Verify root endpoint exposes API metadata and voice endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["docs_url"] == "/docs"
    assert data["health_url"] == "/health"
    assert data["voice_endpoint"] == "/ask-voice"


def test_health_check_endpoint():
    """Verify health check returns status ok and populated vector store."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["vector_count"] > 0
    assert data["collection_name"] == "ecommerce_knowledge_base"


def test_ask_voice_rejects_empty_file():
    """Verify empty audio upload returns 400 Bad Request."""
    response = client.post(
        "/ask-voice",
        files={"file": ("empty.wav", b"", "audio/wav")},
    )
    assert response.status_code == 400


def test_ask_voice_endpoint():
    """Verify /ask-voice normalizes MIME type and returns transcript, answer, and MP3 audio."""
    fake_audio = b"ID3-fake-mp3-bytes"
    mock_pipeline = MagicMock()
    mock_pipeline.process_voice.return_value = {
        "query": "What is the Pro plan price?",
        "answer": "The Pro plan costs 180 dollars per year.",
        "audio_bytes": fake_audio,
        "audio_format": "audio/mp3",
        "voice": "en-US-JennyNeural",
        "sources": ["01_subscription_plans.md"],
    }

    with patch("src.api.main.get_pipeline", return_value=mock_pipeline):
        response = client.post(
            "/ask-voice",
            files={"file": ("query.webm", b"dummy-webm-audio", "audio/webm;codecs=opus")},
            data={"return_audio": "true", "top_k": "3"},
        )

    assert response.status_code == 200
    data = response.json()
    assert data["query"] == "What is the Pro plan price?"
    assert "180" in data["answer"]
    assert data["sources"] == ["01_subscription_plans.md"]
    assert data["audio_format"] == "audio/mp3"
    assert data["voice"] == "en-US-JennyNeural"
    assert base64.b64decode(data["audio_base64"]) == fake_audio

    mock_pipeline.process_voice.assert_called_once()
    call_kwargs = mock_pipeline.process_voice.call_args.kwargs
    assert call_kwargs["mime_type"] == "audio/webm"
