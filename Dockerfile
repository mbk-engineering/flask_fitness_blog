FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV FLASK_APP=run.py

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

# Render injects PORT at runtime; keep 5000 as the local Docker default.
CMD ["sh", "-c", "flask db upgrade && flask seed-db && gunicorn --workers 2 --bind 0.0.0.0:${PORT:-5000} run:app"]
