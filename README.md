# NovaCart Voice-First RAG Copilot

**Live Demo:** https://voice-rag-copilot-d7.streamlit.app

A voice-first Retrieval-Augmented Generation (RAG) assistant for **NovaCart**, a fictional e-commerce platform. All knowledge base documents and evaluation data are synthetic.

Users speak a question, the system transcribes it, retrieves **role-filtered** knowledge base chunks from ChromaDB, generates a concise grounded answer with Gemini, and plays the response back as speech.

---

## Flow

```text
Voice Input (WAV) -> Speech-to-Text (Gemini) -> Role-Filtered Retrieval (ChromaDB) -> Grounded Answer (Gemini) -> Text-to-Speech (Gemini TTS) -> Voice Output (WAV)
```

---

## Features

- **Voice-First Interface:** Built with Streamlit using `st.audio_input` and `st.audio` (`autoplay=True`).
- **Role-Based Access Control (RBAC) in Retrieval:**
  - `customer`: retrieves only `customer` chunks.
  - `internal_ops`: retrieves both `customer` and `internal_ops` chunks.
  - Role filtering happens inside ChromaDB retrieval (never only in the prompt), and the role comes from the app session.
- **Grounded, Spoken-Style Answers:** Restricted strictly to retrieved context, responds in 1–3 short sentences, and returns `"I don't have that information."` when no relevant fact exists.
- **Cloud-Ready Secrets:** Reads `GEMINI_API_KEY`, `GEMINI_MODEL`, and `EMBEDDING_MODEL` from `.env` locally and from `st.secrets` on Streamlit Community Cloud.

---

## Tech Stack

| Layer | Choice |
| --- | --- |
| Language | Python 3.11 |
| Embeddings | `gemini-embedding-001` (`google-genai`) |
| Vector Store | ChromaDB (`chroma_db/`) |
| LLM & STT | `gemini-3.5-flash-lite` |
| TTS | `gemini-3.8-flash-lite-tts` (`Kore` voice) |
| UI | Streamlit (`ui/app.py`) |
| Config | `python-dotenv` / `st.secrets` |

---

## Project Structure

```text
voice-rag-copilot/
├── data/
│   ├── kb/                         # Synthetic NovaCart knowledge base (.md)
│   │   ├── 01_subscription_plans.md
│   │   ├── 02_cancellation_and_refunds.md
│   │   ├── 03_shipping_and_returns.md
│   │   ├── 04_q3_churn_analysis_report.md
│   │   └── 05_product_catalog_faq.md
│   └── eval/
│       └── eval_dataset.json       # Evaluation set (12 English questions used)
├── src/
│   ├── config.py                   # Project paths and settings
│   ├── pipeline.py                 # End-to-end voice pipeline
│   ├── rag/
│   │   ├── ingest.py               # Load, chunk by ## heading, embed, store in ChromaDB
│   │   ├── retriever.py            # Role-filtered vector search
│   │   └── generator.py            # Prompt building and grounded LLM generation
│   ├── voice/
│   │   ├── stt.py                  # Speech-to-text transcription
│   │   └── tts.py                  # Text-to-speech synthesis
│   └── evaluates/
│       └── evaluate_answers.py     # Run evaluation over English eval queries
├── ui/
│   └── app.py                      # Streamlit voice assistant interface
├── .env.example                    # Environment variable template
└── requirements.txt
```

---

## Setup & Run Locally

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment variables:**
   Copy `.env.example` to `.env` and add your Gemini API key:
   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   GEMINI_MODEL=gemini-3.5-flash-lite
   EMBEDDING_MODEL=gemini-embedding-001
   ```

3. **Ingest the knowledge base into ChromaDB:**
   ```bash
   python -m src.rag.ingest
   ```

4. **Launch the Streamlit voice app:**
   ```bash
   streamlit run ui/app.py
   ```

---

## Evaluation

Run the evaluation script against the 12 English questions in `data/eval/eval_dataset.json`:

```bash
python -m src.evaluates.evaluate_answers
```

---
