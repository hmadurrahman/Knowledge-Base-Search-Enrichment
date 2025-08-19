FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_DEFAULT_TIMEOUT=600

WORKDIR /app

RUN apt-get update \
 && apt-get install -y --no-install-recommends build-essential libpq-dev ca-certificates curl \
 && rm -rf /var/lib/apt/lists/*

COPY requirements.txt ./requirements.txt

RUN pip install --no-cache-dir -i https://pypi.org/simple --trusted-host pypi.org --trusted-host files.pythonhosted.org \
      --timeout 600 --retries 10 \
      fastapi "uvicorn[standard]" \
 && pip install --no-cache-dir -i https://pypi.org/simple --trusted-host pypi.org --trusted-host files.pythonhosted.org \
      --timeout 600 --retries 10 \
      pydantic==2.7.1 pydantic-settings==2.3.1 \
 && pip install --no-cache-dir -i https://pypi.org/simple --trusted-host pypi.org --trusted-host files.pythonhosted.org \
      --timeout 600 --retries 10 \
      sqlalchemy==2.0.30 "psycopg[binary,pool]==3.1.19" python-multipart==0.0.9 httpx==0.27.0 \
 && pip install --no-cache-dir -i https://pypi.org/simple --trusted-host pypi.org --trusted-host files.pythonhosted.org \
      --timeout 600 --retries 10 \
      redis==5.0.4 celery==5.3.6 kombu==5.3.5 \
 && pip install --no-cache-dir -i https://pypi.org/simple --trusted-host pypi.org --trusted-host files.pythonhosted.org \
      --timeout 600 --retries 10 \
      openai==1.35.3 tiktoken==0.7.0 \
 && pip install --no-cache-dir -i https://pypi.org/simple --trusted-host pypi.org --trusted-host files.pythonhosted.org \
      --timeout 600 --retries 10 \
      PyPDF2==3.0.1 python-docx==1.1.0 \
 && pip install --no-cache-dir -i https://pypi.org/simple --trusted-host pypi.org --trusted-host files.pythonhosted.org \
      --timeout 600 --retries 10 \
      chromadb==0.5.5

COPY app ./app
COPY scripts ./scripts

CMD ["celery", "-A", "app.workers.celery_app.celery_app", "worker", "-Q", "ingest", "--loglevel=info"]
