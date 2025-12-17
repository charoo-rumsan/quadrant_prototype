# routes/search.py
from fastapi import APIRouter, Query
from services import qdrant_client1

router = APIRouter()

@router.get("/")
def search(
    text: str = Query(..., description="Search query text"),
    filename: str = Query(..., description="Exact filename"),
    top_k: int = Query(5, description="Number of top results"),
):
    results = qdrant_client1.search_by_text_and_filename(
        text=text,
        filename=filename,
        top_k=top_k
    )

    return {"results": results}
