from __future__ import annotations

from collections import deque
from datetime import UTC, datetime
from typing import Any

from app.core.cache import cache_get, cache_set


class AgentStateStore:
    """Redis-backed checkpoints and cross-run engineering memory.

    Redis is used when available. The cache module transparently falls back to
    process memory for the zero-configuration demo.
    """

    def __init__(self) -> None:
        self._recent_memories: deque[dict[str, Any]] = deque(maxlen=25)

    async def save_checkpoint(self, run: dict[str, Any], events: list[dict[str, Any]]) -> None:
        payload = {
            "run": run,
            "events": events,
            "saved_at": datetime.now(UTC).isoformat(),
            "version": 1,
        }
        await cache_set(f"checkpoint:{run['id']}", payload, ttl=86_400)

    async def get_checkpoint(self, run_id: str) -> dict[str, Any] | None:
        return await cache_get(f"checkpoint:{run_id}")

    async def remember_run(self, run: dict[str, Any]) -> None:
        memory = {
            "run_id": run["id"],
            "repository": run["repository"],
            "summary": run.get("summary", ""),
            "finding_titles": [item["title"] for item in run.get("findings", [])],
            "release_gate": run.get("metrics", {}).get("release_gate", "unknown"),
            "created_at": datetime.now(UTC).isoformat(),
        }
        self._recent_memories.appendleft(memory)
        await cache_set(f"memory:run:{run['id']}", memory, ttl=604_800)

    def recent_memories(self) -> list[dict[str, Any]]:
        return list(self._recent_memories)


state_store = AgentStateStore()
