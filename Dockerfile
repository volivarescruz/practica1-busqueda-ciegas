FROM python:3.11-slim

LABEL maintainer="equipo-practica1"
LABEL description="Practica 1 - DFS y BFS: Laberintos, Jarras y 8-Puzzle"

RUN apt-get update && apt-get install -y --no-install-recommends \
        python3-tk \
        tk-dev \
        xvfb \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY . .

RUN pip install --no-cache-dir pytest

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV DISPLAY=:99

CMD ["python", "-m", "pytest", "tests/", "-v", "--tb=short"]
