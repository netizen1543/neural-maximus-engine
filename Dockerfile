FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y build-essential cmake git curl && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN mkdir -p models

EXPOSE 11434

ENV PYTHONUNBUFFERED=1

HEALTHCHECK --interval=30s --timeout=10s CMD curl -f http://localhost:11434/health || exit 1

CMD ["python", "-m", "neural_maximus.api.server"]