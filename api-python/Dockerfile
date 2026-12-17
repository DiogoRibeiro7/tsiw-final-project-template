# Python API. Built from the root of the repository:
#   docker build -f api-python/Dockerfile .
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 \
    TASK_TYPES_FILE=/srv/contract/task_types.json
WORKDIR /srv

COPY contract /srv/contract
COPY api-python /srv/api-python
RUN pip install --no-cache-dir /srv/api-python

WORKDIR /srv/api-python
EXPOSE 8000
CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
