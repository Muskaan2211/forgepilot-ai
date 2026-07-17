from __future__ import annotations
from typing import Any
from app.config import settings


class DemoLLM:
    async def analyze(self, agent: str, task: str, contexts: list[dict[str, Any]]) -> str:
        files = ", ".join(item.get("path", "unknown") for item in contexts[:3]) or "repository snapshot"
        templates = {
            "review": f"Review found an idempotency gap and a missing timeout boundary while analyzing {files}.",
            "security": f"Security analysis identified token handling and outbound request validation risks in {files}.",
            "tests": f"Test generation produced contract, failure-path, and concurrency scenarios for {files}.",
        }
        return templates.get(agent, f"Completed {agent} analysis for: {task}")


async def get_llm():
    if settings.llm_provider == "openai" and settings.openai_api_key:
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model=settings.openai_model, api_key=settings.openai_api_key, temperature=0.1)
    return DemoLLM()
