# Airlock HTTP surface for Cloud Run or Agent Runtime.
# The scan and judge stages run here. The sandbox trial needs Docker access and
# belongs on a worker with the daemon mounted, so it is off by default in the
# hosted path (see src/airlock/server.py).
FROM python:3.12-slim

WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir ".[server]"

ENV PORT=8080
EXPOSE 8080

# Cloud Run sets $PORT. Bind it.
CMD ["sh", "-c", "uvicorn airlock.server:app --host 0.0.0.0 --port ${PORT}"]
