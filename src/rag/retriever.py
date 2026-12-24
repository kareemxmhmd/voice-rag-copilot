import chromadb
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("BAAI/bge-small-en-v1.5")
client = chromadb.PersistentClient(path="chroma_db")
collection = client.get_collection("novacart")


def retrieve(question, role="customer", k=3):
    embedding = model.encode([question], normalize_embeddings=True)

    where = None if role == "internal_ops" else {"role": "customer"}

    result = collection.query(
        query_embeddings=embedding.tolist(),
        n_results=k,
        where=where,
    )
    return list(zip(
        result["documents"][0],
        result["metadatas"][0],
        result["distances"][0],
    ))
