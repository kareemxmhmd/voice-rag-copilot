import os
import tempfile
from pathlib import Path

import streamlit as st

try:
    for key in ("GEMINI_API_KEY", "GEMINI_MODEL", "EMBEDDING_MODEL"):
        if key in st.secrets and key not in os.environ:
            os.environ[key] = str(st.secrets[key])
except Exception:
    pass

from src.rag.generator import answer
from src.voice.stt import transcribe
from src.voice.tts import speak

st.title("NovaCart Voice Assistant")

role = st.sidebar.selectbox("Role (demo)", ["customer", "internal_ops"])

recording = st.audio_input("Ask your question")

if recording:
    with tempfile.TemporaryDirectory() as folder:
        question_path = Path(folder) / "question.wav"
        answer_path = Path(folder) / "answer.wav"
        question_path.write_bytes(recording.getvalue())

        with st.spinner("Thinking..."):
            question = transcribe(question_path)

            reply = answer(question, role)

            speak(reply, answer_path)

        st.audio(answer_path.read_bytes(), format="audio/wav", autoplay=True)