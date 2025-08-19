
# app/api/routes_qa.py (reference)
from fastapi import APIRouter
from pydantic import BaseModel
from typing import List, Optional
from app.services.embeddings import embed_query
from app.services.retriever import search_embedding
from app.services.llm import rag_answer
from app.schemas import QAOut

from app.schemas import QAIn, QAOut, CompletenessIn, CompletenessOut, SearchChunk

router = APIRouter()

class QARequest(BaseModel):
    question: str
    k: int = 6
    doc_ids: Optional[List[str]] = None

@router.post("/qa", response_model=QAOut)
def qa(body: QARequest):
    q_emb = embed_query(body.question)
    rows = search_embedding(q_emb, k=body.k, doc_ids=body.doc_ids)
    answer = rag_answer(body.question, rows)
    return QAOut(answer=answer, citations=rows)



@router.post("/completeness", response_model=CompletenessOut)
def completeness(body: CompletenessIn):
    target = body.question or ("\n".join(body.checklist) if body.checklist else "No checklist provided")
    q_emb = embed_query(target)
    rows = search_embedding(q_emb, k=body.k, doc_ids=body.doc_ids)
    audit = completeness_check(target, rows)
    coverage = "partial"; missing = []; notes = audit.strip()
    low = audit.lower()
    if "complete" in low and "insufficient" not in low and "partial" not in low:
        coverage = "complete"
    elif "insufficient" in low:
        coverage = "insufficient"
    for line in audit.splitlines():
        ls = line.strip("-•* ").strip()
        if not ls:
            continue
        if line.strip().startswith(("-", "*", "•")):
            missing.append(ls)
    return CompletenessOut(coverage=coverage, missing=missing, notes=notes)
