# syntax=docker/dockerfile:1.6

FROM python:3.11-slim AS base
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 PIP_DEFAULT_TIMEOUT=600
WORKDIR /app

# OS deps
RUN apt-get update \
 && apt-get install -y --no-install-recommends build-essential libpq-dev poppler-utils ca-certificates curl \
 && rm -rf /var/lib/apt/lists/*

# Pip cache (huge speed-up on rebuilds)
COPY requirements.txt .
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install --no-cache-dir -i https://pypi.org/simple \
      --trusted-host pypi.org --trusted-host files.pythonhosted.org \
      --timeout 600 --retries 10 \
      -r requirements.txt

# App code
COPY app ./app
COPY scripts ./scripts
RUN mkdir -p /app/data /app/uploads

# Default is API; worker will override CMD in compose
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
