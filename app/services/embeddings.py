from typing import List
from openai import OpenAI
from app.core.config import settings

_client = OpenAI(api_key=settings.OPENAI_API_KEY)

def embed_texts(texts: List[str]) -> List[List[float]]:
    if not texts:
        return []
    resp = _client.embeddings.create(
        model=settings.EMBEDDING_MODEL,
        input=texts
    )
    return [d.embedding for d in resp.data]

def embed_query(text: str) -> List[float]:
    """Convenience for single-query embedding."""
    resp = _client.embeddings.create(
        model=settings.EMBEDDING_MODEL,
        input=[text]
    )
    return resp.data[0].embedding
