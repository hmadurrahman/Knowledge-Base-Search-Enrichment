import os, hashlib
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.core.config import settings
from app.models import Document, Chunk
from app.services.text_extract import extract_text
from app.services.chunker import sliding_window_chunks
from app.services.embeddings import embed_texts
from app.services.vector_store import upsert_chunks

def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8", errors="ignore")).hexdigest()

def ensure_dirs():
    os.makedirs(settings.DATA_DIR, exist_ok=True)
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

def process_document(db: Session, doc_id: str, file_path: str):
    ensure_dirs()
    doc = db.get(Document, doc_id)
    if not doc:
        raise ValueError("Document not found")
    doc.status = "PROCESSING"
    db.commit()

    # 1) Extract + chunk
    content, num_bytes = extract_text(file_path)
    doc.bytes = num_bytes
    db.commit()

    chunks = sliding_window_chunks(
        content,
        chunk_size=settings.CHUNK_SIZE,
        overlap=settings.CHUNK_OVERLAP
    )

    # 2) Embed (batched)
    embeddings = []
    B = settings.BATCH_SIZE
    for i in range(0, len(chunks), B):
        batch = chunks[i:i+B]
        embeddings.extend(embed_texts(batch))

    # 3) Store in Chroma
    upsert_chunks(doc_id, chunks, embeddings)

    # 4) Keep chunk metadata in SQL (optional but helpful)
    hashed = [sha256(c) for c in chunks]
    existing = db.execute(select(Chunk).where(Chunk.doc_id == doc_id)).scalars().all()
    by_ord = {c.ord: c for c in existing}

    for i, (text, h) in enumerate(zip(chunks, hashed)):
        cur = by_ord.get(i)
        if not cur:
            db.add(Chunk(doc_id=doc_id, ord=i, text=text, hash=h))
        else:
            cur.text = text
            cur.hash = h
    for c in existing:
        if c.ord >= len(chunks):
            db.delete(c)

    db.commit()
    doc.status = "COMPLETED"
    db.commit()
