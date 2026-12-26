import sys
import tempfile

from src.rag.generator import answer
from src.voice.stt import transcribe
from src.voice.tts import speak

VALID_ROLES = {"customer", "internal_ops"}


def run(audio_path, role="customer", output_path=None):
    if role not in VALID_ROLES:
        raise ValueError(f"Invalid role '{role}'. Expected one of {sorted(VALID_ROLES)}.")

    question = transcribe(audio_path)
    print("You said:", question)

    reply = answer(question, role)
    print("Answer:  ", reply)

    if output_path is None:
        tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
        output_path = tmp.name
        tmp.close()

    speak(reply, output_path=output_path)
    return {
        "question": question,
        "answer": reply,
        "audio_path": output_path,
    }


if __name__ == "__main__":
    audio_path = sys.argv[1] if len(sys.argv) > 1 else "question.wav"
    role = sys.argv[2] if len(sys.argv) > 2 else "customer"
    result = run(audio_path, role=role)
    print("Audio:   ", result["audio_path"])
