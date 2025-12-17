# services/qdrant_client1.py
from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, PointStruct
from qdrant_client.http.models import Filter, FieldCondition, MatchValue, QueryRequest, ScoredPoint
from dotenv import load_dotenv
import os, uuid
from typing import List, Dict, Any

from sentence_transformers import SentenceTransformer

load_dotenv()

QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")
COLLECTION_NAME = "documents"

if not QDRANT_URL or not QDRANT_API_KEY:
    raise ValueError("Please set QDRANT_URL and QDRANT_API_KEY in your .env")

# 🔹 Embedding model (MUST match vector size)
embedder = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

client = QdrantClient(
    url=QDRANT_URL,
    api_key=QDRANT_API_KEY,
    prefer_grpc=False
)

# 🔹 Ensure collection exists
existing = [c.name for c in client.get_collections().collections]
if COLLECTION_NAME not in existing:
    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(size=384, distance="Cosine")
    )

def store_vectors(chunks, vectors, filename=None):
    """
    Store vector embeddings in Qdrant with optional filename metadata.
    Old points are preserved; unique IDs are generated for each chunk.
    """
    points = []
    for i in range(len(chunks)):
        payload = {"text": chunks[i]}
        if filename:
            payload["filename"] = filename
        # Generate a unique ID for each point
        points.append(PointStruct(id=str(uuid.uuid4()), vector=vectors[i], payload=payload))

    client.upsert(collection_name=COLLECTION_NAME, points=points)


def search_by_text_and_filename(
    text: str,
    filename: str,
    top_k: int = 5
):
    # 1) create vector for query text
    query_vector = embedder.encode(text).tolist()

    # 2) build metadata filter for filename
    filename_filter = Filter(
        must=[
            FieldCondition(
                key="filename",
                match=MatchValue(value=filename)
            )
        ]
    )

    # 3) Build the official Query Request
    query_request = QueryRequest(
        vector=query_vector,
        filter=filename_filter,
        limit=top_k
    )

    # 4) Send the query to Qdrant
    result = client.http.points_api.query_points(
        collection_name=COLLECTION_NAME,
        query_request=query_request
    )

    # 5) Return formatted results
    return [
        {
            "score": p.score,
            "text": p.payload.get("text"),
            "filename": p.payload.get("filename"),
        }
        for p in result.result
    ]