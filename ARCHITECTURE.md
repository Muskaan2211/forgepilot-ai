# Architecture

```text
Next.js command center
  |-- JWT / GitHub OAuth
  |-- REST + Server-Sent Events
  v
FastAPI platform API
  |-- LangGraph coordinator
  |     |-- repository retrieval agent
  |     |-- code-review agent
  |     |-- security-analysis agent
  |     `-- test-generation agent
  |-- human approval policy gate
  |-- RAGAS-compatible evaluation gate
  |-- MCP engineering tools
  v
PostgreSQL + pgvector    Redis cache / memory
  |                         |
  `----------- OpenTelemetry --------> Jaeger / OTLP collector
```

The local demo intentionally degrades gracefully: SQLite replaces PostgreSQL, an in-process cache replaces Redis, and deterministic agent responses replace a paid LLM. Docker mode activates the production-shaped dependencies without changing application code.
