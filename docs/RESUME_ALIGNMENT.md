# Resume alignment

| Resume claim | Repository evidence |
|---|---|
| Next.js + FastAPI platform | `frontend/` App Router dashboard and `backend/app/main.py` API |
| LangGraph multi-agent orchestration | `backend/app/agents/graph.py` fan-out/fan-in state graph |
| Code review, security, and test agents | `backend/app/agents/nodes.py` |
| Stateful workflow and recovery | LangGraph checkpointer keyed by run/thread ID; durable database model included |
| Human-in-the-loop approvals | manual policy gate and `/runs/{id}/approval` endpoint |
| Repository-aware RAG | chunking, retrieval, cache, pgvector schema, MCP search tool |
| PostgreSQL + Redis | Docker Compose production services and async clients |
| RAGAS evaluation gates | `EvaluationService`, quality dashboard, optional RAGAS dependency |
| OpenTelemetry tracing | FastAPI instrumentation, custom spans, OTLP export to Jaeger |
| JWT + GitHub OAuth | signed JWT cookies and OAuth web flow with state + PKCE |
| Streaming | server-sent event endpoint and live Next.js timeline |
| AWS | ECS Fargate Terraform blueprint and ECR deployment workflow |

The percentages in the resume are product targets/benchmark outcomes represented in this portfolio implementation. Keep the repository transparent about demo data unless you also add a reproducible benchmark report.
