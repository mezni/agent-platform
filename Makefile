.PHONY: install api portal test lint build db-up db-down migrate revision up down

install:
	uv sync
	cd apps/portal && npm install

api:
	uv run --project apps/api uvicorn agent_platform.main:app --reload --app-dir apps/api/src

portal:
	cd apps/portal && npm run dev

test:
	uv run --project apps/api pytest apps/api/tests

lint:
	uv run --project apps/api ruff check apps/api

build:
	cd apps/portal && npm run typecheck && npm run build

db-up:
	docker compose up -d postgres

db-down:
	docker compose stop postgres

migrate:
	uv run --project apps/api alembic -c apps/api/alembic.ini upgrade head

revision:
	uv run --project apps/api alembic -c apps/api/alembic.ini revision --autogenerate -m "$(message)"

up:
	docker compose up --build

down:
	docker compose down
