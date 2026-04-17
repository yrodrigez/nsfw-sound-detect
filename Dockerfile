FROM python:3.10-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PANNS_LABELS_PATH=/opt/panns_data/class_labels_indices.csv

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        build-essential \
        ffmpeg \
        libsndfile1 \
        ca-certificates \
        curl \
        wget \
    && rm -rf /var/lib/apt/lists/*

RUN useradd --create-home --uid 1001 appuser
WORKDIR /app

COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

RUN mkdir -p /opt/panns_data /home/appuser/panns_data \
    && curl -fsSL -o /opt/panns_data/class_labels_indices.csv \
        "http://storage.googleapis.com/us_audioset/youtube_corpus/v1/csv/class_labels_indices.csv" \
    && ln -sf /opt/panns_data/class_labels_indices.csv \
        /home/appuser/panns_data/class_labels_indices.csv \
    && chown -R appuser:appuser /opt/panns_data /home/appuser/panns_data

COPY app ./app

USER appuser

EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=3s --start-period=120s --retries=5 \
    CMD curl -fsS http://localhost:8000/healthz || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
