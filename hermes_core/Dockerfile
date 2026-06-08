FROM python:3.11-slim

WORKDIR /app

COPY pyproject.toml .
RUN pip install --no-cache-dir -e .

COPY config/ config/
COPY src/ src/

EXPOSE 8000

CMD ["uvicorn", "hermes_core.src.main:app", "--host", "0.0.0.0", "--port", "8000"]
