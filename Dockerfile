# ──────────────────────────────────────────────────────────────────────────────
# Dockerfile - Practica 1: Busqueda a Ciegas
# Imagen Python 3.11-slim con tkinter + Xvfb para GUI headless
# ──────────────────────────────────────────────────────────────────────────────
FROM python:3.11-slim

LABEL maintainer="equipo-practica1"
LABEL description="Practica 1 - DFS y BFS: Laberintos, Jarras y 8-Puzzle"

# Dependencias del sistema: tkinter + display virtual Xvfb
RUN apt-get update && apt-get install -y --no-install-recommends \
        python3-tk \
        tk-dev \
        xvfb \
        x11-utils \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY . .

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV DISPLAY=:99

# Por defecto ejecuta los tests; para la GUI usar:
#   docker run -e DISPLAY=$DISPLAY -v /tmp/.X11-unix:/tmp/.X11-unix practica1 python main.py
CMD ["python", "-m", "pytest", "tests/", "-v", "--tb=short"]
