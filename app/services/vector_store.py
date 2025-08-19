# app/services/vector_store.py
from __future__ import annotations
from typing import List, Dict, Any, Optional
import chromadb
from chromadb.config import Settings
from app.core.config import settings

# Persistent Chroma DB on disk
_client = chromadb.PersistentClient(
    path=f"{settings.DATA_DIR}/chroma",
    settings=Settings(anonymized_telemetry=False),
)

# A single collection for all chunks
_collection = _client.get_or_create_collection(
    name="kb_chunks",
    metadata={"hnsw:space": "cosine"},  # cosine distance for OpenAI embeddings
)

def upsert_chunks(doc_id: str, texts: List[str], embeddings: List[List[float]]) -> int:
    """
    Upsert chunk texts and embeddings for a document.
    - ids are stable per (doc_id, ord) to allow re-ingestion/updates.
    - metadatas store doc_id and ord for later filtering & citations.
    """
    if not texts:
        return 0
    assert len(texts) == len(embeddings), "texts and embeddings size mismatch"

    ids = [f"{doc_id}:{i}" for i in range(len(texts))]
    metadatas = [{"doc_id": doc_id, "ord": i} for i in range(len(texts))]

    # Chroma requires lists for all fields
    _collection.upsert(
        ids=ids,
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas,
    )
    return len(texts)

def delete_document(doc_id: str) -> int:
    """
    Remove all chunks for a document from the vector store.
    """
    # fetch ids first, then delete
    res = _collection.get(where={"doc_id": doc_id}, include=["metadatas"])
    ids = res.get("ids", [])
    if ids:
        _collection.delete(ids=ids)
    return len(ids)

def query(embedding: List[float], k: int = 6, doc_ids: Optional[List[str]] = None) -> List[Dict[str, Any]]:
    """
    Query top-k most similar chunks. Optionally filter to a subset of documents.
    Returns rows = [{doc_id, ord, text, score}, ...], score ~ cosine similarity.
    """
    where = None
    if doc_ids:
        where = {"doc_id": {"$in": doc_ids}}

    res = _collection.query(
        query_embeddings=[embedding],
        n_results=max(1, k),
        where=where,
        include=["documents", "metadatas", "distances"],
    )

    rows: List[Dict[str, Any]] = []
    if res and res.get("documents"):
        docs = res["documents"][0]
        metas = res["metadatas"][0]
        dists = res["distances"][0]
        for text, meta, dist in zip(docs, metas, dists):
            rows.append({
                "doc_id": meta["doc_id"],
                "ord": int(meta["ord"]),
                "text": text,
                # Chroma returns distance (1 - cosine_sim) for cosine space.
                "score": 1.0 - float(dist),
            })
    return rows
