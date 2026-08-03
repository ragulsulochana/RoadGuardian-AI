FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/srv/roadguardian

WORKDIR /srv/roadguardian

RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential libpq-dev curl \
    && rm -rf /var/lib/apt/lists/*

COPY backend/pyproject.toml /srv/roadguardian/backend/pyproject.toml
COPY backend/requirements.txt /srv/roadguardian/backend/requirements.txt

RUN pip install --upgrade pip setuptools wheel \
    && pip install -r /srv/roadguardian/backend/requirements.txt

COPY . /srv/roadguardian

EXPOSE 8000

CMD ["sh", "-c", "alembic -c backend/database/alembic.ini upgrade head && uvicorn backend.app.main:app --host 0.0.0.0 --port 8000"]
