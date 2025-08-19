from typing import List, Dict
from openai import OpenAI
from app.core.config import settings

_client = OpenAI(api_key=settings.OPENAI_API_KEY)

SYSTEM_PROMPT = (
    "You are a careful assistant. Answer using ONLY the provided context. "
    "If the answer isn't clearly in the context, say you don't have enough information."
)

def _format_context(rows: List[Dict]) -> str:
    # rows: [{'doc_id', 'ord', 'text', 'score'}, ...]
    parts = []
    total = 0
    for r in rows:
        t = r["text"].strip()
        if not t:
            continue
        if total + len(t) > settings.MAX_CONTEXT_CHARS:
            break
        parts.append(f"[doc={r['doc_id']} ord={r['ord']} score={r['score']:.3f}]\n{t}")
        total += len(t)
    return "\n\n".join(parts)

def rag_answer(question: str, rows: List[Dict]) -> str:
    context = _format_context(rows)
    user = f"Question:\n{question}\n\nContext:\n{context}\n\nInstructions: Cite doc_id/ord in-line when relevant."
    resp = _client.chat.completions.create(
        model=settings.LLM_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user},
        ],
        temperature=0.2,
    )
    return resp.choices[0].message.content.strip()

def completeness_check(question_or_checklist: str, contexts: List[Dict]) -> str:
    context_joined = "\n\n".join(c["text"][:1200] for c in contexts)
    prompt = (
        "You are auditing document coverage. Given the checklist or question below and the provided context, "
        "determine what is missing. Return a short, structured summary.\n\n"
        f"Checklist or Question:\n{question_or_checklist}\n\n"
        f"Context:\n{context_joined}\n\n"
        "Return:\n- Coverage: complete | partial | insufficient\n"
        "- Missing bullet list (if any)\n- One-paragraph notes (<= 5 sentences)"
    )
    resp = client.chat.completions.create(
        model=settings.LLM_MODEL,
        messages=[
            {"role": "system", "content": "Be strict and objective. Prefer 'partial' if in doubt."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.2,
    )
    return resp.choices[0].message.content.strip()
