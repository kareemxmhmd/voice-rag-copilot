# NovaCart Voice RAG Copilot

**A simple, bilingual (Egyptian Arabic & English) Voice-In / Voice-Out RAG assistant grounded in company knowledge—designed to be clean, maintainable by a Junior AI Engineer, and ready to integrate with any application.**

> **Live Streamlit Demo:** [NovaCart Voice Copilot](https://voice-rag-copilot-d7.streamlit.app)

---

## 1. The Why (Business Problem)

Enable **NovaCart** customers and operations staff to ask questions naturally by voice—in Egyptian Arabic, English, or mixed dialect—and receive accurate, spoken answers strictly grounded in official company policies and reports, instead of manual document search or rigid phone menus.

---

## 2. High-Level Architecture

The system exposes **two entrypoints** (an interactive Streamlit app and an API-only FastAPI service) over a **single shared pipeline** (`src/pipeline.py`):

```mermaid
flowchart LR
    Client["Client App (Web / Mobile / Bot)"] -->|"Audio Upload (POST /ask-voice)"| API["FastAPI REST API (src/api/main.py)"]
    UI["Streamlit App (ui/app.py)"] -->|"Mic Input"| Pipe["VoiceRAGPipeline (src/pipeline.py)"]
    API --> Pipe

    Pipe -->|"1. Transcribe"| STT["Gemini Audio STT (src/voice/stt.py)"]
    STT -->|"2. Retrieve Top-K"| DB["ChromaDB Vector Store (vector_store/)"]
    Docs["Company Markdown Docs (data/raw/*.md)"] -->|"Chunk & Embed"| DB
    DB -->|"3. Grounded Spoken Answer"| LLM["Gemini RAG Generator (src/rag/generator.py)"]
    LLM -->|"4. Synthesize MP3"| TTS["Edge-TTS (src/voice/tts.py)"]
```

### Core Components
- **Ingestion (`src/rag/ingest.py`):** Splits company Markdown documents (`data/raw/*.md`) by section headers (`max_chunk_chars=1200`), embeds them via `gemini-embedding-001`, and persists them locally in **ChromaDB** (`vector_store/`).
- **Speech-to-Text (`src/voice/stt.py`):** Sends uploaded audio (`WAV`, `MP3`, `WebM`, `OGG`, `M4A`) directly to **Gemini Multimodal Audio** for verbatim bilingual and code-switching transcription.
- **RAG Core (`src/rag/retriever.py`, `src/rag/generator.py`, `src/rag/prompts.py`):** Retrieves top-`k` chunks (`top_k=3`, cosine similarity) and generates a concise (2–4 sentences), strictly grounded, markdown-free answer ready for speech.
- **Text-to-Speech (`src/voice/tts.py`):** Automatically detects Arabic vs. English and synthesizes MP3 audio in memory using **Microsoft Edge-TTS** (`ar-EG-SalmaNeural` / `en-US-JennyNeural`).

---

## 3. Architecture Decisions & Trade-offs

| Decision | Why We Chose It | Trade-off |
| :--- | :--- | :--- |
| **Gemini Multimodal Audio for STT** instead of local Whisper | Zero GPU or local model weights required; handles Egyptian Arabic + English code-switching (*Pro Plan, Refund*) natively. | Adds external API network latency, per-request cost, and full dependency on Gemini availability. |
| **Microsoft `edge-tts`** instead of paid Neural TTS (e.g., ElevenLabs) or local TTS | Free, lightweight, and provides natural Egyptian Arabic and English neural voices with no GPU needed. | Relies on an unofficial public endpoint without an enterprise SLA and adds a network round-trip per response. |
| **Turn-based Audio Upload (`POST /ask-voice` + Base64 MP3)** instead of WebSockets streaming | Much simpler codebase for a Junior AI Engineer and straightforward for any web, mobile, or bot client to integrate via HTTP `multipart/form-data`. | Higher perceived latency (waits for STT → RAG → TTS to finish before playback) and does not support barge-in/interruption. |
| **Local Persistent ChromaDB + Header Chunking** instead of managed Vector DB + Hybrid Search | Zero external infrastructure setup (`vector_store/` auto-populates if empty) while preserving document/section context. | Single-node storage (not horizontally scalable as-is) and dense-only retrieval (can be weaker than hybrid BM25 + vector search on exact SKUs or numbers). |
| **Stateless Single-Turn Pipeline** with strict spoken prompting | Prevents policy/pricing hallucinations and keeps responses short and predictable without conversation-state bugs. | No multi-turn conversation memory for follow-up questions (e.g., *"What about the Basic plan?"*). |

---

## 4. Impact & Limitations

### Impact
- **Clean, Junior-Friendly Codebase:** Simplified to a focused structure with both a standalone **Streamlit UI** (`ui/app.py`) and an integration-ready **FastAPI service** (`GET /`, `GET /health`, `POST /ask-voice`), verified with **9/9 passing tests** in `pytest`.
- **Grounded Accuracy (from a prior 18-query text-mode benchmark):**
  - **100%** source retrieval hit rate & **100%** spoken-style compliance (zero markdown symbols).
  - **97.22%** faithfulness and **87.22%** overall correctness (**95.83%** English vs. **70.0%** Arabic/mixed).

### Limitations
1. **End-to-End Latency:** The prior 18-query text-to-audio benchmark measured **12.6 s mean latency** (**25.7 s P95**), making this suitable for turn-based voice assistance rather than real-time phone-call latency.
2. **Arabic / Code-Switching Accuracy Gap:** Mixed Arabic/English queries scored lower (`70.0%`) than English queries (`95.83%`) in the prior benchmark and need further prompt/retrieval tuning.
3. **Static Knowledge & No Auth:** Reads only static Markdown files in `data/raw/` (no live database/order actions), and the FastAPI endpoints currently have no authentication or rate limiting—add both before public production exposure.
4. **External Service Dependency:** Requires active internet access and availability of both Google Gemini API and `edge-tts`.

---