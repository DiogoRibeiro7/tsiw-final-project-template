# Python worker, the same for both API variants. Built from the root:
#   docker build -f worker/Dockerfile .
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /srv

COPY ds /srv/ds
COPY worker /srv/worker
COPY contract /srv/contract
RUN pip install --no-cache-dir /srv/ds /srv/worker

CMD ["python", "-m", "project_worker"]
