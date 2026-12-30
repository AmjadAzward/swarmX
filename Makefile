.PHONY: setup dev test build seed migrate verify-system clean
setup:
	cd backend && uv sync --locked
	cd frontend && npm ci
dev:
	@trap 'kill $$pid' EXIT INT TERM; (cd backend && exec uv run uvicorn app.main:app) & pid=$$!; cd frontend && npm run dev
test:
	cd backend && uv run pytest -q
	cd frontend && npm run typecheck
build:
	cd frontend && npm run build
seed:
	curl -fsS -H 'Content-Type: application/json' -d '{}' http://127.0.0.1:8000/api/v1/seed
migrate:
	cd backend && uv run alembic upgrade head
verify-system:
	curl -fsS http://127.0.0.1:8000/api/v1/system
clean:
	rm -rf frontend/.next backend/.pytest_cache backend/.ruff_cache
.PHONY: docker-up docker-down
docker-up:
	docker compose up --build -d
docker-down:
	docker compose down
.PHONY: workers-up workers-down
workers-up:
	docker compose -f docker-compose.yml -f compose.workers.yml up -d --build
workers-down:
	docker compose -f docker-compose.yml -f compose.workers.yml down
.PHONY: doctor doctor-docker
doctor:
	cd backend && uv run --inexact python -m app.doctor
doctor-docker:
	cd backend && uv run --inexact python -m app.doctor --docker
