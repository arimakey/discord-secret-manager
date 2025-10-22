# syntax=docker/dockerfile:1
FROM python:3.11-slim

# System deps (optional, keep minimal)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
  && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python deps first for better layer caching
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY src ./src
COPY main.py ./main.py

# Copy env file if present at build time (optional). Typically provided at runtime via env_file.
# COPY .env ./.env

# Ensure the working directory contains the SQLite db path used by the app
VOLUME ["/app/data"]

# Default command
CMD ["python", "main.py"]
