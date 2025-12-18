# routes/search.py
from fastapi import APIRouter, Query
from services import qdrant_client1
from typing import List, Dict

router = APIRouter()

@router.get("/")
def search(
    filename: str = Query(..., description="Exact filename to search for"),
    top_k: int = Query(10, description="Number of top results"),
):
    results = qdrant_client1.search_by_filename(
        filename=filename,
        top_k=top_k
    )

    return {"results": results}