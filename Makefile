.PHONY: install api portal test test-api test-portal lint build up down

install:
	uv sync
	cd apps/portal && npm install

api:
	uv run --project apps/api uvicorn agent_platform.main:app --reload --app-dir apps/api/src

portal:
	cd apps/portal && npm run dev

test: test-api test-portal

test-api:
	uv run --project apps/api pytest apps/api/tests

test-portal:
	cd apps/portal && npm test

lint:
	uv run --project apps/api ruff check apps/api

build:
	cd apps/portal && npm run build

up:
	docker compose up --build

down:
	docker compose down
