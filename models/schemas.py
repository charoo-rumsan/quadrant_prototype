from pydantic import BaseModel
from typing import Optional

class SearchQuery(BaseModel):
    query: str
    top_k: int = 5
    filename: Optional[str] = None  # optional filename filter
