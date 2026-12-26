import base64
import tempfile
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from starlette.concurrency import run_in_threadpool

from src.rag.generator import answer
from src.voice.stt import transcribe
from src.voice.tts import speak

app = FastAPI()

@app.get("/")
def home():
    return FileResponse("web/index.html")

def process(audio):
    with tempfile.TemporaryDirectory() as folder:
        question_path = Path(folder) / "question.wav"
        answer_path = Path(folder) / "answer.wav"
        question_path.write_bytes(audio)

        question = transcribe(question_path)
        reply = answer(question, "customer")  # public users are customers
        speak(reply, answer_path)

        return {
            "question": question,
            "answer": reply,
            "audio": base64.b64encode(answer_path.read_bytes()).decode(),
        }

@app.post("/api/ask")
async def ask(request: Request):
    audio = await request.body()
    if not audio or len(audio) > 4_000_000:
        raise HTTPException(400, "Recording is empty or too long.")
    return await run_in_threadpool(process, audio)