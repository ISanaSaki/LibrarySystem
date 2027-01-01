FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

RUN addgroup --system --gid 10001 appuser \
    && adduser --system --uid 10001 --ingroup appuser --home /home/appuser appuser

COPY --chown=appuser:appuser . .

ENV PYTHONDONTWRITEBYTECODE=1
USER appuser

EXPOSE 8000

CMD ["bash", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
