FROM python:3.14-slim

#Get uv from the official binary
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

COPY pyproject.toml ./

#Install dependencies
RUN uv sync --no-install-project

COPY *.py ./
COPY static/ ./static/
COPY templates/ ./templates/

RUN mkdir -p data

CMD ["uv", "run", "--no-sync", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
