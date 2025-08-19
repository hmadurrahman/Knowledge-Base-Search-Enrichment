# app/workers/tasks.py
from sqlalchemy.orm import Session
from app.core.db import SessionLocal
from app.services.ingestion import process_document
from app.workers.celery_app import celery_app  # <- import our configured app

@celery_app.task(name="ingest_document")       # <- bind task to our app (not shared_task)
def ingest_document_task(doc_id: str, file_path: str):
    db: Session = SessionLocal()
    try:
        process_document(db, doc_id, file_path)
    finally:
        db.close()
