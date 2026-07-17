SHELL := /bin/bash

.PHONY: setup dev backend frontend test lint docker-up docker-down verify clean

setup:
	./scripts/bootstrap.sh

dev:
	./scripts/run-dev.sh

backend:
	cd backend && .venv/bin/uvicorn app.main:app --reload --port 8000

frontend:
	cd frontend && npm run dev

test:
	cd backend && .venv/bin/pytest -q
	cd frontend && npm run build

lint:
	cd backend && .venv/bin/ruff check app tests
	cd frontend && npm run lint

docker-up:
	docker compose up --build

docker-down:
	docker compose down

verify:
	./scripts/verify.sh

clean:
	rm -rf backend/.venv backend/.pytest_cache backend/forgepilot.db frontend/node_modules frontend/.next
