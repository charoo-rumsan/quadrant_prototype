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

# Ensure collection exists and create payload index for filename
existing = [c.name for c in client.get_collections().collections]
if COLLECTION_NAME not in existing:
    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(size=384, distance="Cosine")
    )

# 🔹 Create keyword index on "filename" for fast & allowed exact matching
# This is idempotent — safe to run every time (will skip if already exists)
try:
    client.create_payload_index(
        collection_name=COLLECTION_NAME,
        field_name="filename",
        field_schema="keyword"   # Exact string match index
    )
    print("Payload index on 'filename' created or already exists.")
except Exception as e:
    if "already exists" not in str(e).lower():
        print(f"Warning: Could not create index on filename: {e}")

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


def search_by_filename(
    filename: str,
    top_k: int = 10
) -> List[Dict[str, Any]]:
    """
    Search for all chunks belonging to a specific filename using filter-only query.
    Uses the new query_points API (available in v1.10+) with query=None → pure metadata retrieval.
    """
    filename_filter = Filter(
        must=[
            FieldCondition(
                key="filename",
                match=MatchValue(value=filename)
            )
        ]
    )

    result = client.query_points(
        collection_name=COLLECTION_NAME,
        query=None,                  # No vector query → pure filter retrieval
        query_filter=filename_filter,
        limit=top_k,
        with_payload=True,
        with_vectors=False
    )

    return [
        {
            "id": str(point.id),
            "filename": point.payload.get("filename"),
            "text": point.payload.get("text"),
            "score": point.score if point.score is not None else None  # score is None for filter-only
        }
        for point in result.points
    ]


def delete_by_filename(filename: str) -> Dict[str, Any]:
    """
    Delete ALL points with the given filename directly using a filter.
    No need to first search for IDs — much faster and safer.
    """
    filename_filter = Filter(
        must=[
            FieldCondition(
                key="filename",
                match=MatchValue(value=filename)
            )
        ]
    )

    operation_result = client.delete(
        collection_name=COLLECTION_NAME,
        points_selector=filename_filter,   # Direct filter selector
        wait=True                          # Wait for completion (recommended)
    )

    deleted_count = operation_result.points_deleted if hasattr(operation_result, 'points_deleted') else 0

    if deleted_count == 0:
        return {"status": "no_matches", "deleted_count": 0, "filename": filename}

    return {
        "status": "completed",
        "deleted_count": deleted_count,
        "filename": filename
    }    