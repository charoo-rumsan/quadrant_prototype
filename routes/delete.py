# routes/delete.py
from fastapi import APIRouter, Query, HTTPException
from services import qdrant_client1
from typing import Dict, Any

router = APIRouter()

@router.delete("/delete-by-filename")
async def delete_by_filename_route(
    filename: str = Query(..., description="Exact filename to delete")
) -> Dict[str, Any]:
    """
    Delete all points with the given filename from the Qdrant collection.
    
    Example:
        DELETE /delete-by-filename?filename=example.txt
    """
    try:
        result = qdrant_client1.delete_by_filename(filename=filename)
        if result["status"] == "no_matches":
            raise HTTPException(
                status_code=404,
                detail=f"No documents found with filename: {filename}"
            )
        return result
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error deleting documents: {str(e)}"
        )