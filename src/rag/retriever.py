
import os
import chromadb
from dotenv import load_dotenv
from google import genai

from src.config import CHROMA_DIR

load_dotenv()

EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "gemini-embedding-001")

genai_client = genai.Client(
    api_key=os.environ.get("GEMINI_API_KEY")
)

client = chromadb.PersistentClient(path=str(CHROMA_DIR))


def _get_collection():
    try:
        return client.get_collection("novacart")
    except Exception:
        from src.rag.ingest import build_index
        build_index()
        return client.get_collection("novacart")


def retrieve(question, role="customer", k=3):
    collection = _get_collection()

    response = genai_client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=[question],
    )

    embedding = response.embeddings[0].values

    where = None if role == "internal_ops" else {"role": "customer"}

    result = collection.query(
        query_embeddings=[embedding],
        n_results=k,
        where=where,
    )

    return list(zip(
        result["documents"][0],
        result["metadatas"][0],
        result["distances"][0],
    ))
