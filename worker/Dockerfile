# Worker em Python, igual para as duas variantes de API. Construído a partir da raiz:
#   docker build -f worker/Dockerfile .
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /srv

COPY ds /srv/ds
COPY worker /srv/worker
COPY contrato /srv/contrato
RUN pip install --no-cache-dir /srv/ds /srv/worker

CMD ["python", "-m", "projeto_worker"]
