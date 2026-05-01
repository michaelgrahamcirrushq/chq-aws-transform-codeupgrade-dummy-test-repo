# Dockerfile  –  local development / CI image
# Base image pinned to python:3.13-slim
# Updated from python:3.8-slim for Python 3.13 compatibility

FROM python:3.13-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY lambda_functions/ ./lambda_functions/
COPY tests/ ./tests/

# Set Python path
ENV PYTHONPATH=/app
ENV TABLE_NAME=activities-local
ENV AWS_DEFAULT_REGION=us-east-1

CMD ["python", "-m", "pytest", "tests/", "-v"]
