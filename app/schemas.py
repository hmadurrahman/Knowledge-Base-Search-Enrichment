from pydantic import BaseModel
from typing import List, Optional
class IngestResponse(BaseModel):
    doc_id: str
    status: str
class SearchChunk(BaseModel):
    doc_id: str
    ord: int
    text: str
    score: float
class SearchResponse(BaseModel):
    chunks: List[SearchChunk]
class QAIn(BaseModel):
    question: str
    doc_ids: Optional[List[str]] = None
    k: int = 6
class QAOut(BaseModel):
    answer: str
    citations: List[SearchChunk]
class CompletenessIn(BaseModel):
    checklist: Optional[List[str]] = None
    question: Optional[str] = None
    doc_ids: Optional[List[str]] = None
    k: int = 10
class CompletenessOut(BaseModel):
    coverage: str  # 'complete' | 'partial' | 'insufficient'
    missing: List[str]
    notes: str
