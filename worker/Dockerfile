FROM python:3.15.3
ENV PYTHONUNBUFFERED=1

WORKDIR /app
RUN pip install --no-cache-dir uv

COPY pyproject.toml .

RUN uv pip install --system --no-cache -r pyproject.toml
COPY worker/app/ .

CMD ["celery", "-A", "main", "worker", "-l", "info"]