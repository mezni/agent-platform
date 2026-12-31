# Development Guide

## Requirements

Python 3.12+, uv, Node.js 22+, npm. Docker is optional.

## Setup

From the repository root:

```bash
cp .env.example .env
uv sync
cd apps/portal && npm install
```

## Run the API

```bash
uv run --project apps/api uvicorn agent_platform.main:app --reload --app-dir apps/api/src
```

## Run the portal

```bash
cd apps/portal
npm run dev
```

## Environment

Copy `.env.example` to `.env`. Pydantic Settings reads environment variables and the local `.env` file. Do not commit `.env`.

## Docker

```bash
docker compose up --build
```

## Git workflow

Use one feature branch per implementation increment. Keep commits focused and use conventional commit messages, for example:

```bash
git switch -c feature/01-project-foundation
git add .
git commit -m "feat(platform): initialize API and portal shell"
```
