import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

from src.rag.retriever import retrieve

load_dotenv() 
client = genai.Client()
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")


INSTRUCTIONS = """You are NovaCart's voice assistant.
Use only facts from the context. Do not invent policies or numbers.
You may apply those facts to the customer's case, for example by
comparing amounts, and then answer yes or no with the reason.
"Pounds" means Egyptian pounds (EGP).
If the context has no relevant fact, say exactly:
I don't have that information.
Use 1-3 short sentences in plain spoken English."""


def answer(question, role="customer"):
    results = retrieve(question, role)
    context = "\n\n".join(text for text, _, _ in results)

    response = client.models.generate_content(
        model=MODEL,
        contents=f"Context:\n{context}\n\nQuestion: {question}",
        config=types.GenerateContentConfig(system_instruction=INSTRUCTIONS),
    )
    return response.text
