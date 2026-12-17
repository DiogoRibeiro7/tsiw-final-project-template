# API em Python. Construída a partir da raiz do repositório:
#   docker build -f api-python/Dockerfile .
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 \
    FICHEIRO_TIPOS_TAREFA=/srv/contrato/tipos_tarefa.json
WORKDIR /srv

COPY contrato /srv/contrato
COPY api-python /srv/api-python
RUN pip install --no-cache-dir /srv/api-python

WORKDIR /srv/api-python
EXPOSE 8000
CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
