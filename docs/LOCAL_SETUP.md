# Local setup

## Fast path: demo mode

1. Install Python 3.11 or 3.12, Node.js 22, and Git.
2. Open the project folder in VS Code.
3. Run `cp .env.example .env`.
4. Run `./scripts/bootstrap.sh`.
5. Run `./scripts/run-dev.sh`.
6. Open `http://localhost:3000`.

The demo mode needs no OpenAI key, PostgreSQL, Redis, or GitHub OAuth credentials. It uses SQLite and deterministic agent responses while still executing the real LangGraph workflow.

## Full infrastructure mode

1. Install Docker Desktop and make sure it is running.
2. Copy `.env.example` to `.env`.
3. Change `JWT_SECRET`.
4. Run `docker compose up --build`.
5. Open the dashboard at `http://localhost:3000`.
6. Open Jaeger at `http://localhost:16686`.
7. Open the API contract at `http://localhost:8000/api/docs`.

## Optional real LLM mode

Set `LLM_PROVIDER=openai`, add `OPENAI_API_KEY`, and restart the backend. The deterministic mode is intentionally the default so a recruiter can run the repository without paid credentials.
