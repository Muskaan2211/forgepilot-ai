# Upload to GitHub

From the project root:

```bash
git init
git add .
git commit -m "Build ForgePilot multi-agent engineering platform"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/forgepilot-ai.git
git push -u origin main
```

Before pushing, verify that `.env` is ignored:

```bash
git status --ignored
```

Create a new empty GitHub repository named `forgepilot-ai`; do not add a README, license, or `.gitignore on GitHub because those files are already included.

Recommended repository settings:

- About: `Production-style multi-agent engineering assistant with LangGraph, repository RAG, RAGAS gates, OpenTelemetry, and human approvals.`
- Topics: `ai-agents`, `langgraph`, `fastapi`, `nextjs`, `rag`, `ragas`, `opentelemetry`, `redis`, `postgresql`, `mcp`, `aws`, `typescript`
- Pin this repository first on your profile.
- Add a screenshot of the dashboard after running it locally.
