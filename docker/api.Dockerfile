FROM python:3.12-slim

WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
COPY config ./config
COPY schemas ./schemas
COPY docs ./docs
RUN pip install --no-cache-dir .

EXPOSE 8080
CMD ["uvicorn", "vbconnection_rag.api.app:app", "--host", "0.0.0.0", "--port", "8080"]
