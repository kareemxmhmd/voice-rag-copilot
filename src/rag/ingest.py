
import os
import re
import chromadb
from dotenv import load_dotenv
from google import genai

from src.config import CHROMA_DIR, KB_DIR

load_dotenv()

EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "gemini-embedding-001")


def get_role(file_name, heading):
    if "churn" in file_name.lower() or heading.startswith("Internal"):
        return "internal_ops"
    return "customer"


def load_chunks():
    chunks = []

    for path in sorted(KB_DIR.glob("*.md")):
        text = path.read_text(encoding="utf-8")

        if not text.strip():
            continue

        title = text.splitlines()[0].lstrip("# ")
        parts = re.split(r"(?m)^(?=##)", text)

        for i, part in enumerate(parts):
            lines = part.strip().splitlines()

            if not lines:
                continue

            heading = lines[0].lstrip("# ")
            body = "\n".join(lines[1:]).strip()

            if i == 0:
                heading = "Overview"
                body = part.strip()

            if not body:
                continue

            chunks.append({
                "text": f"{title} > {heading}\n{body}",
                "source": path.name,
                "role": get_role(path.name, heading),
            })

    return chunks


def build_index():
    chunks = load_chunks()

    if not chunks:
        raise ValueError("No knowledge base chunks found.")

    texts = [c["text"] for c in chunks]

    genai_client = genai.Client(
        api_key=os.environ.get("GEMINI_API_KEY")
    )

    try:
        result = genai_client.models.embed_content(
            model=EMBEDDING_MODEL,
            contents=texts,
        )
    except Exception as exc:
        print("Embedding Error:", type(exc).__name__)
        print("Details:", str(exc))
        raise

    embeddings = [e.values for e in result.embeddings]

    if len(embeddings) != len(chunks):
        raise ValueError("Embedding count does not match chunk count.")

    client = chromadb.PersistentClient(path=str(CHROMA_DIR))

    try:
        client.delete_collection("novacart")
    except Exception:
        pass

    collection = client.create_collection(
        "novacart",
        metadata={"hnsw:space": "cosine"},
    )

    collection.add(
        ids=[f"chunk-{i}" for i in range(len(chunks))],
        embeddings=embeddings,
        documents=texts,
        metadatas=[
            {"source": c["source"], "role": c["role"]}
            for c in chunks
        ],
    )

    print("Stored chunks:", collection.count())


if __name__ == "__main__":
    build_index()
