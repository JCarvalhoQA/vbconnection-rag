FROM python:3.12-slim

WORKDIR /app
COPY pyproject.toml README.md ./
COPY mkdocs.yml ./
COPY docs ./docs
COPY scripts/mkdocs_status_hook.py ./scripts/mkdocs_status_hook.py
RUN pip install --no-cache-dir ".[docs]"

EXPOSE 8000
CMD ["mkdocs", "serve", "--dev-addr", "0.0.0.0:8000"]
