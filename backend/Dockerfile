FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /usr/local/bin/uv
WORKDIR /srv
COPY pyproject.toml uv.lock ./
ARG EXTRAS=""
RUN uv sync --locked --no-dev --no-install-project $EXTRAS && useradd -m swarm && mkdir /data && chown swarm /data
COPY app app
COPY migrations migrations
COPY alembic.ini ./
USER swarm
ENV SWARM_DATA=/data
CMD ["sh","-c",".venv/bin/alembic upgrade head && exec .venv/bin/uvicorn app.main:app --host 0.0.0.0 --no-proxy-headers"]
