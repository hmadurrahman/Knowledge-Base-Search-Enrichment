from typing import List, Optional, Dict, Any
from app.services.vector_store import query

def search_embedding(embedding: List[float], k: int = 6, doc_ids: Optional[List[str]] = None) -> List[Dict[str, Any]]:
    return query(embedding=embedding, k=k, doc_ids=doc_ids)
