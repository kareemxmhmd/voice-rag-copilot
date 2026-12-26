import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(http_options={"api_version": "v1beta"})
MODEL = os.getenv("TTS_MODEL", "gemini-3.8-flash-lite-tts")

def speak(text, output_path="answer.wav"):
    response = client.models.generate_content(
        model=MODEL,
        contents=[{"role": "user", "parts": [{"text": text}]}],
        config={
            "response_modalities": ["AUDIO"],
            "speech_config": {"voice_config": {"voice": "Kore"}},
        },
    )
    audio = response.candidates[0].content.parts[0].inline_data.data
    with open(output_path, "wb") as f:
        f.write(audio)
    return output_path
