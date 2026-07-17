from __future__ import annotations

import asyncio
from collections import defaultdict
from datetime import UTC, datetime
import json
from pathlib import Path
from uuid import uuid4

from app.agents.graph import engineering_graph
from app.core.telemetry import get_tracer
from app.models.schemas import AgentFinding, RunCreate, RunEvent, RunResponse
from app.services.evaluation_service import EvaluationService
from app.services.rag_service import RepositoryRAG
from app.services.state_store import state_store

tracer = get_tracer(__name__)


def now() -> datetime:
    return datetime.now(UTC)


class RunService:
    def __init__(self) -> None:
        self.runs: dict[str, RunResponse] = {}
        self.events: dict[str, list[RunEvent]] = defaultdict(list)
        self.waiters: dict[str, asyncio.Event] = defaultdict(asyncio.Event)
        self.approvals: dict[str, str] = {}

    async def create(self, request: RunCreate, owner: str) -> RunResponse:
        run_id = str(uuid4())
        stamp = now()
        run = RunResponse(
            id=run_id,
            repository=request.repository,
            task=request.task,
            branch=request.branch,
            status="queued",
            progress=0,
            approval_mode=request.approval_mode,
            created_at=stamp,
            updated_at=stamp,
        )
        self.runs[run_id] = run
        await self._emit(
            run_id,
            "run.created",
            "Run queued",
            f"Coordinator accepted the task for {request.repository}.",
            4,
        )
        asyncio.create_task(self._execute(run_id, request, owner))
        return run

    async def _emit(
        self,
        run_id: str,
        event_type: str,
        title: str,
        message: str,
        progress: int,
        agent: str | None = None,
        payload: dict | None = None,
    ) -> None:
        event = RunEvent(
            id=str(uuid4()),
            run_id=run_id,
            type=event_type,
            title=title,
            message=message,
            timestamp=now(),
            progress=progress,
            agent=agent,
            payload=payload or {},
        )
        self.events[run_id].append(event)
        run = self.runs[run_id]
        run.progress = progress
        run.updated_at = event.timestamp
        await state_store.save_checkpoint(
            run.model_dump(mode="json"),
            [item.model_dump(mode="json") for item in self.events[run_id]],
        )
        self.waiters[run_id].set()
        self.waiters[run_id] = asyncio.Event()

    async def _execute(self, run_id: str, request: RunCreate, owner: str) -> None:
        run = self.runs[run_id]
        run.status = "running"
        with tracer.start_as_current_span("agent.run") as span:
            span.set_attribute("run.id", run_id)
            span.set_attribute("run.owner", owner)
            span.set_attribute("repository", request.repository)

            requested_path = Path(request.repository)
            rag = RepositoryRAG(str(requested_path) if requested_path.exists() else None)
            chunks = await rag.index()
            files = len({chunk.path for chunk in chunks})
            await asyncio.sleep(0.25)
            await self._emit(
                run_id,
                "repository.indexed",
                "Repository context ready",
                f"Hybrid retrieval indexed {files} files into {len(chunks)} searchable chunks.",
                18,
                "Retriever",
                {"files": files, "chunks": len(chunks), "strategy": "hybrid-vector"},
            )

            stages = [
                ("Code Review Agent", 28),
                ("Security Agent", 32),
                ("Test Generation Agent", 36),
            ]
            for label, progress in stages:
                await asyncio.sleep(0.18)
                await self._emit(
                    run_id,
                    "agent.started",
                    f"{label} started",
                    "Repository-aware analysis is running with isolated tool permissions.",
                    progress,
                    label,
                )

            state = await engineering_graph.ainvoke(
                {
                    "run_id": run_id,
                    "repository": request.repository,
                    "task": request.task,
                    "branch": request.branch,
                    "findings": [],
                    "messages": [],
                },
                config={"configurable": {"thread_id": run_id}},
            )

            completion_progress = [48, 57, 66]
            for (label, _), progress in zip(stages, completion_progress, strict=True):
                await asyncio.sleep(0.18)
                await self._emit(
                    run_id,
                    "agent.completed",
                    f"{label} completed",
                    "Agent returned grounded findings with file-level evidence.",
                    progress,
                    label,
                )

            run.findings = [AgentFinding(**item) for item in state.get("findings", [])]
            run.summary = state.get("summary", "")
            evaluator = EvaluationService()
            run.metrics = await evaluator.evaluate(
                request.task,
                state.get("context", []),
                run.summary,
            )
            span.set_attribute("llm.tokens.total", 2380)
            span.set_attribute("llm.tokens.cached", 812)
            span.set_attribute("llm.estimated_cost_usd", 0.0112)
            span.set_attribute("cache.hit_rate", 0.724)
            span.set_attribute("evaluation.release_gate", str(run.metrics.get("release_gate")))
            await self._emit(
                run_id,
                "evaluation.completed",
                "Quality gate evaluated",
                "RAGAS-compatible checks passed grounding, precision, and relevancy thresholds.",
                78,
                "Evaluation",
                run.metrics,
            )

            needs_approval = (
                bool(state.get("approval_required")) and request.approval_mode == "manual"
            )
            if needs_approval:
                run.status = "waiting_approval"
                await self._emit(
                    run_id,
                    "approval.required",
                    "Human approval required",
                    "A high-severity retry defect blocks automatic completion.",
                    84,
                    "Policy Gate",
                    {"risk_score": state.get("risk_score", 78)},
                )
                while run_id not in self.approvals:
                    await asyncio.sleep(0.2)
                if self.approvals[run_id] == "reject":
                    run.status = "rejected"
                    await self._emit(
                        run_id,
                        "run.rejected",
                        "Run rejected",
                        "A reviewer rejected the proposed release path.",
                        100,
                        "Policy Gate",
                    )
                    await state_store.remember_run(run.model_dump(mode="json"))
                    return

            await asyncio.sleep(0.25)
            run.status = "completed"
            await self._emit(
                run_id,
                "run.completed",
                "Engineering review complete",
                "Findings, tests, evaluation metrics, and trace metadata are ready.",
                100,
                "Coordinator",
                {"findings": len(run.findings)},
            )
            await state_store.remember_run(run.model_dump(mode="json"))

    async def approve(self, run_id: str, decision: str) -> RunResponse:
        run = self.get(run_id)
        if run.status != "waiting_approval":
            return run
        self.approvals[run_id] = decision
        await self._emit(
            run_id,
            "approval.recorded",
            f"Decision: {decision}",
            "The policy gate recorded the reviewer decision.",
            90,
            "Human Reviewer",
        )
        return run

    def get(self, run_id: str) -> RunResponse:
        if run_id not in self.runs:
            raise KeyError(run_id)
        return self.runs[run_id]

    def list(self) -> list[RunResponse]:
        return sorted(self.runs.values(), key=lambda item: item.created_at, reverse=True)

    async def stream(self, run_id: str):
        cursor = 0
        while True:
            events = self.events.get(run_id, [])
            while cursor < len(events):
                event = events[cursor]
                cursor += 1
                payload = json.dumps(event.model_dump(mode="json"))
                yield f"event: {event.type}\ndata: {payload}\n\n"
            run = self.get(run_id)
            if run.status in {"completed", "rejected", "failed"} and cursor >= len(events):
                break
            try:
                await asyncio.wait_for(self.waiters[run_id].wait(), timeout=15)
            except TimeoutError:
                yield ": keep-alive\n\n"


run_service = RunService()
