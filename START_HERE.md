# Start Here: ForgePilot AI

This guide gets the project running in VS Code on macOS with no paid API key.

## 1. Unzip and open the project

```bash
unzip forgepilot-ai-ready.zip
cd forgepilot-ai
code .
```

If the `code` command is unavailable, open VS Code and choose **File -> Open Folder**, then select `forgepilot-ai`.

## 2. Check prerequisites

```bash
python3 --version
node --version
git --version
```

Use Python 3.11 or 3.12 and Node.js 22. Docker Desktop is only required for the full infrastructure mode.

## 3. Install dependencies

From the VS Code terminal:

```bash
cp .env.example .env
chmod +x scripts/*.sh
./scripts/bootstrap.sh
```

This creates `backend/.venv`, installs the Python packages, and installs the Next.js packages.

## 4. Start the zero-key demo

```bash
./scripts/run-dev.sh
```

Open:

- Dashboard: http://localhost:3000
- API docs: http://localhost:8000/api/docs

Keep the terminal running. Press `Control + C` to stop both servers.

## 5. Test the product in the browser

1. Keep `forgepilot/sample-repo` and the prefilled engineering task.
2. Leave **Human approval gate** enabled.
3. Click **Launch review**.
4. Watch the retrieval, code-review, security, and test agents stream into the timeline.
5. Inspect the evidence-backed findings, RAG quality scores, token/cost analytics, and traces.
6. Approve the paused run to complete the release gate.

The included sample repository intentionally contains safe demonstration defects so every recruiter sees a consistent run.

## 6. Run all checks

```bash
./scripts/verify.sh
```

The script runs backend lint/tests and a production Next.js build.

## 7. Run the full Docker architecture

After starting Docker Desktop:

```bash
docker compose up --build
```

Open:

- Dashboard: http://localhost:3000
- FastAPI: http://localhost:8000/api/docs
- Jaeger: http://localhost:16686
- MCP: http://localhost:8001/mcp

Stop everything with:

```bash
docker compose down
```

## 8. Upload to GitHub

Create an empty GitHub repository named `forgepilot-ai`. Do not add a README or license on GitHub because this project already contains both.

Then run:

```bash
git init
git add .
git commit -m "Build ForgePilot multi-agent engineering platform"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/forgepilot-ai.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub username. Then add repository topics such as `agentic-ai`, `langgraph`, `fastapi`, `nextjs`, `rag`, `mcp`, `opentelemetry`, and `genai`.

For screenshots, profile pinning, and the repository description, follow `docs/GITHUB_UPLOAD.md`.
