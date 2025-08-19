import os, shutil, httpx
from fastapi import APIRouter, UploadFile, File, Query, HTTPException
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.db import get_db
from app.models import Document
from app.schemas import IngestResponse  # assumes you have this pydantic model
from app.services.ingestion import process_document

router = APIRouter()

@router.post("/ingest/upload", response_model=IngestResponse)
async def ingest_upload(
    file: UploadFile = File(...),
    sync: bool = Query(True, description="Run ingestion synchronously and return when completed"),
):
    db: Session = next(get_db())
    doc = Document(name=file.filename, source="upload", status="PENDING")
    db.add(doc); db.commit(); db.refresh(doc)

    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    dest_path = os.path.join(settings.UPLOAD_DIR, f"{doc.id}_{file.filename}")
    with open(dest_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    if sync:
        try:
            process_document(db, doc.id, dest_path)
        except Exception as e:
            doc.status = "FAILED"; db.commit()
            raise HTTPException(status_code=500, detail=str(e))
        db.refresh(doc)
        return IngestResponse(doc_id=doc.id, status=doc.status)
    else:
        # async path could enqueue Celery; omitted since you asked for sync completion
        return IngestResponse(doc_id=doc.id, status=doc.status)

@router.post("/ingest/url", response_model=IngestResponse)
async def ingest_url(
    url: str,
    sync: bool = Query(True, description="Run ingestion synchronously and return when completed"),
):
    db: Session = next(get_db())
    filename = url.split("/")[-1] or "downloaded_file"
    doc = Document(name=filename, source="url", status="PENDING")
    db.add(doc); db.commit(); db.refresh(doc)

    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    dest_path = os.path.join(settings.UPLOAD_DIR, f"{doc.id}_{filename}")
    async with httpx.AsyncClient(follow_redirects=True, timeout=60.0) as client:
        resp = await client.get(url)
        resp.raise_for_status()
        with open(dest_path, "wb") as f:
            f.write(resp.content)

    if sync:
        try:
            process_document(db, doc.id, dest_path)
        except Exception as e:
            doc.status = "FAILED"; db.commit()
            raise HTTPException(status_code=500, detail=str(e))
        db.refresh(doc)
        return IngestResponse(doc_id=doc.id, status=doc.status)
    else:
        return IngestResponse(doc_id=doc.id, status=doc.status)

@router.get("/documents/{doc_id}", response_model=IngestResponse)
def get_document_status(doc_id: str):
    db: Session = next(get_db())
    doc = db.get(Document, doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return IngestResponse(doc_id=doc.id, status=doc.status)
