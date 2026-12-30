FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /usr/local/bin/uv
WORKDIR /srv
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project --extra worker && useradd -m swarm
COPY app app
USER swarm
CMD [".venv/bin/celery","-A","app.worker:app","worker","--concurrency=2","--loglevel=WARNING"]
