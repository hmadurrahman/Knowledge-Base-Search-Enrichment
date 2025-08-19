from fastapi import APIRouter, Query
from typing import Optional, List
from app.services.embeddings import embed_query
from app.services.retriever import search_embedding

router = APIRouter()

@router.get("/search")
def search(q: str = Query(...), k: int = Query(6), doc_ids: Optional[str] = None):
    emb = embed_query(q)
    subset = doc_ids.split(",") if doc_ids else None
    rows = search_embedding(emb, k=k, doc_ids=subset)
    return {"query": q, "k": k, "results": rows}
