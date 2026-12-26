# AGENTS.md: Voice-First RAG Copilot
 
## Project
A voice assistant for NovaCart, a fictional e-commerce company. All data is synthetic.
 
Flow: voice -> speech-to-text -> retrieval (filtered by role) -> LLM answer -> text-to-speech.
 
Users:
- `customer`: sees only `customer` chunks.
- `internal_ops`: sees `customer` and `internal_ops` chunks.
 
Language: English only.
 
## How to work with me
- Go step by step. One small step at a time.
- Before writing code, explain the concept in simple English with an example.
- Ask me one question to check I understood, then wait for my answer.
- After building, tell me how to run it and what output to expect.
- Do not start the next step until I confirm the current one works.
 
## Structure
    data/kb/           knowledge base (.md)
    data/eval/         eval_dataset.json
    ingest.py      load, chunk, embed, store
    retriever.py   search with role filter
    generator.py   build prompt, call LLM
    stt.py         speech to text
    tts.py         text to speech
    pipeline.py    connect all parts
    app.py             voice interface
    evaluate.py        run the eval set
 
## Stack
- Python with a `3.11`
- `sentence-transformers` (`BAAI/bge-small-en-v1.5`) for embeddings
- `chromadb` for the vector store
- `python-dotenv` for secrets
- LLM, speech-to-text, text-to-speech and UI: not chosen yet. Ask before adding one.
 
## Commands
    pip install -r requirements.txt
    python src/ingest.py
 
## Status
- [x] Knowledge base and 18 eval questions (use only the 12 with `"language": "en"`)
- [x] Setup
- [x] Chunking by `##` heading
- [x] Embeddings and vector store
- [x] Retrieval with role filter
- [x] Answer generation
- [x] Evaluation
- [x] Speech-to-text and text-to-speech
- [ ] Interface and README
 
## Rules
- Filter by role inside retrieval, never only in the prompt.
- Take the role from the app session, not from what the user says.
- Answer only from retrieved chunks. If the answer is not there, say so.
- Reply in English.
- Keep spoken answers short: one to three sentences.
- Never commit `.env` or API keys.
- Do not edit `data/eval/` to make tests pass.
- Keep code simple and readable. Add a library only when needed.
 
## Done means
- The script runs without errors.
- Retrieval returns the files listed in `source_files`.
- A `customer` query never returns an `internal_ops` chunk.
- The README and the Status list are updated.
 
