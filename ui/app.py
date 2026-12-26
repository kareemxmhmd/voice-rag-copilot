
import os
import sys
import tempfile
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

try:
    for key in ("GEMINI_API_KEY", "GEMINI_MODEL", "EMBEDDING_MODEL"):
        if key in st.secrets and key not in os.environ:
            os.environ[key] = str(st.secrets[key])
except Exception:
    pass

if not os.environ.get("GEMINI_API_KEY"):
    st.error("Missing `GEMINI_API_KEY`. Add it in Streamlit Cloud → Settings → Secrets.")
    st.stop()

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
            try:
                question = transcribe(question_path)

                if not question or not question.strip():
                    st.warning("Could not hear a question. Please try recording again.")
                    st.stop()

                st.write("You:", question)

                from src.rag.generator import answer

                reply = answer(question, role)

                st.write("Assistant:", reply)

                speak(reply, answer_path)

            except Exception as exc:
                print("Error:", type(exc).__name__, str(exc))
                st.error(f"Something went wrong: {exc}")
                st.stop()

        if answer_path.exists():
            st.audio(answer_path.read_bytes(), format="audio/wav", autoplay=True)
        else:
            st.error("Could not generate audio response.")
