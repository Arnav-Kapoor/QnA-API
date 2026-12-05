FROM python:3.11-slim
WORKDIR /app

ENV PIP_DEFAULT_TIMEOUT=300 \
    PIP_RETRIES=10 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# 1. CPU-only torch first, so sentence-transformers won't pull the CUDA build
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install torch --index-url https://download.pytorch.org/whl/cpu

# 2. everything else (torch is already satisfied, so pip skips it)
COPY requirements.txt .
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install -r requirements.txt

COPY . .
ENV VECTORSTORE_DIR=/data/vectorstore USERS_DB=/data/users.db
RUN mkdir -p /data
EXPOSE 8000
CMD ["uvicorn","app:app","--host","0.0.0.0","--port","8000"]

