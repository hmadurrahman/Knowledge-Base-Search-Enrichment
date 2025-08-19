
# Wand AI — Knowledge Base Search & Enrichment (Backend Challenge)

A FastAPI backend that ingests documents, chunks & embeds them (OpenAI), stores vectors in **ChromaDB**, supports semantic search, and RAG Q&A with citations.  

---

## ✨ Features
- **Ingest** via upload (PDF/DOCX/TXT), extract text, chunk, embed, and store in **ChromaDB**.
- **Sync ingestion option**: `?sync=true` ensures embeddings are created before returning, with `"status": "complete"` and a `doc_id`.
- **Semantic search** across thousands of chunks with cosine similarity.
- **Q&A (RAG)** endpoint: combines retrieved chunks + LLM (OpenAI GPT) to answer queries with citations.
- **Lightweight setup**: no Postgres or Celery required, fully local and reproducible.

---

## 🚀 Quick Start

```bash
# 1. Create environment
conda create -n wand python=3.11 -y
conda activate wand

# 2. Install dependencies
pip install -r requirements.txt

# 3. Add your OpenAI API key
echo "OPENAI_API_KEY=sk-..." > .env

# 4. Run API
uvicorn app.main:app --reload --port 8000
```

API docs: [http://localhost:8000/docs](http://localhost:8000/docs)

---

## 🔌 API Usage

### Health
```bash
curl http://localhost:8000/api/health
```

### Ingest (Upload)
```bash
curl -F "file=@/path/to/your.pdf" "http://localhost:8000/api/ingest/upload?sync=true"
```
Response:
```json
{
  "doc_id": "41ca2782-a135-46ac-8162-276924be37b1",
  "status": "complete"
}
```

### Search
```bash
curl "http://localhost:8000/api/search?q=custom%20software%20development&k=5"
```

### Q&A
```bash
curl -X POST http://localhost:8000/api/qa   -H "Content-Type: application/json"   -d '{
    "question": "Summarize the key FAQs and their answers.",
    "k": 6
}'
```

---

## 🛠 Design Decisions & Trade-offs
- **ChromaDB**: chosen over pgvector for speed of setup and no external dependencies. Keeps vectors local to the project.  
- **OpenAI**: used purely as an **integration**, not for core AI development (per assignment scope).  
- **Sync ingestion**: added `?sync=true` mode so the client knows when embeddings are complete.  
- **Chunking**: sliding window (1000 tokens with 200 overlap) balances context size with search granularity.  
- **Trade-off**: Chroma is less scalable than Postgres + pgvector in enterprise settings, but ideal for a 24h challenge.

---

## 🧑‍💻 Local Development
```bash
# install deps
pip install -r requirements.txt

# run server
uvicorn app.main:app --reload --port 8000
```

---

## 📺 Demo (5 min)
1. Run API locally (`uvicorn ...`).
2. Health check (`/api/health`).
3. Upload a document (`/api/ingest/upload?sync=true`) → get `doc_id` and `"status": "complete"`.
4. Search (`/api/search`) → relevant chunks.
5. Q&A (`/api/qa`) → short answer + citations.

---

## 📂 Endpoints
- `GET /api/health` — health check  
- `POST /api/ingest/upload?sync=true` — ingest document (waits until embeddings are created)  
- `GET /api/search?q=...&k=...` — semantic search  
- `POST /api/qa` — RAG Q&A  
