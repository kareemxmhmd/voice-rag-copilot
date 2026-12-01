"""Voice RAG Generator module.

Combines the vector retriever and Gemini LLM to generate strictly grounded,
conversational spoken-style answers with per-stage latency tracking.
"""

import re
import time
from typing import Any, Dict, Optional
from google.genai import types

from src.config import settings
from src.gemini_client import generate_with_retry, get_gemini_client
from src.rag.prompts import VOICE_SYSTEM_PROMPT, build_rag_prompt
from src.rag.retriever import VoiceRetriever


def sanitize_for_speech(text: str) -> str:
    """Removes all markdown formatting to make text clean for TTS."""
    # Remove markdown headers (#, ##, etc.)
    cleaned = re.sub(r"^#{1,6}\s*", "", text, flags=re.MULTILINE)
    # Remove bullet markers (*, -, +, •)
    cleaned = re.sub(r"^\s*[\*\-\+•]\s+", "", cleaned, flags=re.MULTILINE)
    # Remove bold, italics, code, strikethrough: *, **, _, __, `, ~
    cleaned = re.sub(r"[\*\_`~]", "", cleaned)
    # Remove markdown links: [text](url) -> text
    cleaned = re.sub(r"\[([^\]]+)\]\([^\)]+\)", r"\1", cleaned)
    # Remove brackets
    cleaned = re.sub(r"[\[\]]", "", cleaned)
    # Collapse multiple whitespaces/newlines into smooth speech pauses
    cleaned = re.sub(r"\n+", " ", cleaned)
    cleaned = re.sub(r"\s{2,}", " ", cleaned)
    return cleaned.strip()


class VoiceRAGGenerator:
    """Generates voice-ready answers using retrieved context and Gemini LLM."""

    def __init__(
        self,
        retriever: Optional[VoiceRetriever] = None,
        model_name: Optional[str] = None,
        api_key: Optional[str] = None,
    ):
        self.retriever = retriever or VoiceRetriever()
        self.model_name = model_name or settings.gemini_model
        self.client = get_gemini_client(api_key)

    def generate(
        self,
        query: str,
        top_k: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Runs the complete Retrieval + Generation pipeline with latency timing."""
        # 1. Retrieval stage
        t0 = time.perf_counter()
        retrieved_chunks = self.retriever.retrieve(query, top_k=top_k)
        t_retrieval = time.perf_counter()
        retrieval_ms = round((t_retrieval - t0) * 1000, 2)

        context_texts = [c["content"] for c in retrieved_chunks]
        sources = list(dict.fromkeys(c["source"] for c in retrieved_chunks))

        # 2. Generation stage
        prompt = build_rag_prompt(query, context_texts)
        gen_config = types.GenerateContentConfig(
            system_instruction=VOICE_SYSTEM_PROMPT,
            temperature=0.2,
        )

        response = generate_with_retry(
            client=self.client,
            contents=prompt,
            model_name=self.model_name,
            config=gen_config,
        )

        t_llm = time.perf_counter()
        llm_ms = round((t_llm - t_retrieval) * 1000, 2)
        total_ms = round((t_llm - t0) * 1000, 2)

        raw_answer = response.text or ""
        clean_answer = sanitize_for_speech(raw_answer)

        return {
            "query": query,
            "answer": clean_answer,
            "raw_answer": raw_answer,
            "sources": sources,
            "retrieval_ms": retrieval_ms,
            "llm_ms": llm_ms,
            "total_ms": total_ms,
            "chunks_count": len(retrieved_chunks),
            "retrieved_chunks": retrieved_chunks,
        }


# Convenience function
def generate_voice_answer(query: str, top_k: Optional[int] = None) -> Dict[str, Any]:
    """Helper function to execute retrieval + generation directly."""
    generator = VoiceRAGGenerator()
    return generator.generate(query, top_k=top_k)
