import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client()
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

def transcribe(audio_path):
    audio = Path(audio_path).read_bytes()
    response = client.models.generate_content(
        model=MODEL,
        contents=[
            "Write the exact words spoken in this English audio. "
            "Return only the transcript. Do not answer the question.",
            types.Part.from_bytes(data=audio, mime_type="audio/wav"),
        ],
    )
    return response.text.strip()
