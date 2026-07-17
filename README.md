<div align="center">
  <img src="frontend/public/forgepilot-mark.svg" width="82" alt="ForgePilot logo" />
  <h1>ForgePilot AI</h1>
  <p><strong>Multi-Agent Engineering Assistant Platform</strong></p>
  <p>Repository-aware code review, security analysis, test generation, evaluation gates, memory, tracing, authentication, and live streaming in one production-shaped application.</p>
</div>

## Why this repository is different

ForgePilot is not a chat wrapper and the main experience is not Swagger UI. It is a custom engineering command center that shows the complete lifecycle of an agent run: repository retrieval, specialist fan-out, evidence-backed findings, RAG quality evaluation, human approval, and OpenTelemetry traces.

The project runs without paid credentials in deterministic demo mode, then upgrades to PostgreSQL/pgvector, Redis, GitHub OAuth, a real LLM provider, and OTLP tracing through configuration.

## Platform capabilities

| Area | Implementation |
|---|---|
| Frontend | Next.js 16 App Router, React 19, TypeScript, responsive custom dashboard |
| API | FastAPI, Pydantic, async services, REST and Server-Sent Events |
| Agent orchestration | LangGraph state graph with retrieval, review, security, tests, synthesis, and policy gate |
| Stateful execution | Run/thread IDs, LangGraph checkpointer, persisted run and memory models |
| RAG | Repository chunking, hybrid lexical fallback, pgvector schema, Redis caching |
| Evaluation | RAGAS-compatible faithfulness, context precision, relevancy, and regression release gate |
| Observability | OpenTelemetry FastAPI instrumentation, custom spans, token/cost analytics, Jaeger |
| Authentication | JWT HTTP-only cookie, demo session, GitHub OAuth web flow with state and PKCE |
| Agent integration | MCP server exposing repository search and release-gate tools |
| Infrastructure | Docker Compose, PostgreSQL, Redis, Jaeger, AWS ECS Fargate Terraform blueprint, GitHub Actions |

## Architecture

```text
                           GitHub OAuth / JWT
                                   |
+-------------------+     REST + SSE     +---------------------------+
| Next.js Dashboard | <----------------> | FastAPI Platform API      |
| Command Center    |                    |                           |
+-------------------+                    |  LangGraph Coordinator    |
                                         |       |                   |
                                         |  Repository Retrieval     |
                                         |    /      |       \       |
                                         | Review  Security  Tests   |
                                         |    \      |       /       |
                                         |   Synthesis + RAGAS Gate  |
                                         |          |                |
                                         |   Human Approval Gate     |
                                         +----------+----------------+
                                                    |
                         +--------------------------+------------------+
                         |                          |                  |
                 PostgreSQL + pgvector          Redis          OpenTelemetry
                                                               -> Jaeger
```

## Run locally in VS Code

For a copy-paste walkthrough, begin with [`START_HERE.md`](START_HERE.md).

### Prerequisites

- Python 3.11 or 3.12
- Node.js 22
- Git
- VS Code

### Option A: fastest demo mode

This mode uses SQLite, an in-process cache fallback, and deterministic agent outputs. No Docker or API key is required.

```bash
cp .env.example .env
./scripts/bootstrap.sh
./scripts/run-dev.sh
```

Open:

- Dashboard: `http://localhost:3000`
- API contract: `http://localhost:8000/api/docs`

On macOS, you may need to run `chmod +x scripts/*.sh` once if executable permissions were removed while unzipping.

### Option B: full infrastructure mode

Install and start Docker Desktop, then run:

```bash
cp .env.example .env
docker compose up --build
```

Open:

- Dashboard: `http://localhost:3000`
- API: `http://localhost:8000/api/docs`
- Jaeger traces: `http://localhost:16686`
- MCP tools: `http://localhost:8001/mcp`
- PostgreSQL: `localhost:5432`
- Redis: `localhost:6379`

Stop the stack with:

```bash
docker compose down
```

## First demo run

1. Keep the prefilled repository and task.
2. Leave **Human approval gate** enabled.
3. Select **Launch review**.
4. Watch retrieval and the three specialist agents stream events into the timeline.
5. Review the code, security, and test findings.
6. Approve the high-risk result to let the coordinator finish.
7. Show the RAGAS quality gate and OpenTelemetry spans.

The included `sample-repo` contains a controlled retry/idempotency defect, a callback validation gap, and incomplete tests so the demo produces realistic findings consistently.

## GitHub OAuth setup

The demo JWT login works immediately. To enable real GitHub login:

1. On GitHub, open **Settings -> Developer settings -> OAuth Apps -> New OAuth App**.
2. Application name: `ForgePilot Local`.
3. Homepage URL: `http://localhost:3000`.
4. Authorization callback URL: `http://localhost:8000/api/v1/auth/github/callback`.
5. Copy the client ID and client secret into `.env`.
6. Restart the backend.

```env
GITHUB_CLIENT_ID=your-client-id
GITHUB_CLIENT_SECRET=your-client-secret
```

The backend validates OAuth state, uses PKCE, retrieves the GitHub identity server-side, and issues its own signed JWT cookie.

## Optional real LLM mode

The default mode is deterministic so recruiters can run the repository without an account or API charge. To use an OpenAI-compatible LangChain model, install the optional dependency and update `.env`:

```bash
cd backend
.venv/bin/pip install "langchain-openai>=1.0,<2" "tiktoken>=0.9,<1"
```

```env
LLM_PROVIDER=openai
OPENAI_API_KEY=your-key
OPENAI_MODEL=gpt-4.1-mini
```

## RAGAS evaluation

The zero-key evaluator produces deterministic, RAGAS-compatible quality signals so the dashboard and release gate work offline. To add live RAGAS evaluations:

```bash
cd backend
.venv/bin/pip install "ragas==0.4.3"
```

Then set `RAGAS_ENABLED=true` and connect the evaluation service to the model configuration appropriate for your environment.

## MCP server

ForgePilot includes an MCP server with repository search and release-gate tools.

```bash
cd backend
.venv/bin/python -m app.mcp_server
```

The streamable HTTP MCP endpoint starts on `http://localhost:8001/mcp`, separately from the FastAPI application. It can be inspected with the Model Context Protocol Inspector.

## Quality checks

Run the complete verification suite:

```bash
./scripts/verify.sh
```

Or run each side independently:

```bash
cd backend
.venv/bin/ruff check app tests
.venv/bin/pytest -q

cd ../frontend
npm run lint
npm run build
```

## Repository structure

```text
forgepilot-ai/
├── backend/
│   ├── app/agents/          # LangGraph state, nodes, prompts, graph
│   ├── app/api/routes/      # Auth, runs, analytics, repositories, health
│   ├── app/core/            # Database, Redis, security, telemetry
│   ├── app/services/        # Run engine, RAG, evaluation, LLM adapter
│   ├── app/mcp_server.py    # MCP engineering tools
│   └── tests/
├── frontend/
│   ├── src/app/             # Next.js App Router
│   ├── src/components/      # Command center UI
│   └── src/lib/             # Typed API client and models
├── sample-repo/             # Deterministic engineering review fixture
├── sql/                     # pgvector initialization
├── infra/aws/               # ECS Fargate Terraform blueprint
├── .github/workflows/       # CI and AWS deployment
├── docs/                    # Setup, demo, deployment, resume mapping
└── docker-compose.yml
```

## Production design decisions

- **Graceful degradation:** local development works when PostgreSQL, Redis, OTLP, OAuth, or a model provider is unavailable.
- **Streaming over polling:** agent progress is delivered through Server-Sent Events.
- **Human control:** high-risk findings pause the workflow before completion.
- **Grounded outputs:** findings include file and line evidence from repository context.
- **Quality before release:** retrieval regressions can block completion.
- **Observable cost:** trace records include latency, token counts, and estimated cost.
- **Secure auth boundary:** GitHub tokens stay server-side; clients receive a short-lived application JWT.

## Resume alignment

This repository directly demonstrates:

> Architected an AI engineering assistant using Next.js, FastAPI, and LangGraph, orchestrating code-review, security-analysis, and test-generation agents through stateful workflows with checkpoint recovery and human-in-the-loop approvals.

> Built repository-aware RAG and evaluation with PostgreSQL, Redis, vector search, RAGAS-compatible release gates, OpenTelemetry tracing, token analytics, and caching.

See [`docs/RESUME_ALIGNMENT.md`](docs/RESUME_ALIGNMENT.md) for a file-by-file evidence map. The 45% review-time and 28% inference-cost figures are represented as portfolio benchmark targets/demo outcomes; publish a reproducible benchmark dataset before presenting them as independently audited production measurements.

## Upload to GitHub

Create an empty GitHub repository named `forgepilot-ai`, then run from this folder:

```bash
git init
git add .
git commit -m "Build ForgePilot multi-agent engineering platform"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/forgepilot-ai.git
git push -u origin main
```

Detailed profile, topic, screenshot, and pinning steps are in [`docs/GITHUB_UPLOAD.md`](docs/GITHUB_UPLOAD.md).

## Interview material

- [`docs/DEMO_SCRIPT.md`](docs/DEMO_SCRIPT.md): three-minute walkthrough
- [`ARCHITECTURE.md`](ARCHITECTURE.md): system design summary
- [`docs/AWS_DEPLOYMENT.md`](docs/AWS_DEPLOYMENT.md): production cloud blueprint
- [`SECURITY.md`](SECURITY.md): secret handling and auth notes
- [`docs/VALIDATION.md`](docs/VALIDATION.md): checks completed before packaging

## License

MIT
