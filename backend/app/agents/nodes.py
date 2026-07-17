from __future__ import annotations

from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

from app.agents.prompts import CODE_REVIEW_PROMPT, SECURITY_PROMPT, TEST_PROMPT
from app.agents.state import EngineeringState
from app.services.llm import DemoLLM, get_llm
from app.services.rag_service import RepositoryRAG


class StructuredFinding(BaseModel):
    severity: Literal["info", "low", "medium", "high", "critical"]
    title: str = Field(min_length=5, max_length=120)
    detail: str = Field(min_length=10, max_length=800)
    file: str | None = None
    line: int | None = Field(default=None, ge=1)
    recommendation: str = Field(min_length=10, max_length=800)


class StructuredAgentResult(BaseModel):
    summary: str = Field(min_length=10, max_length=1000)
    finding: StructuredFinding


def _finding(
    agent: str,
    severity: str,
    title: str,
    detail: str,
    file: str,
    line: int,
    recommendation: str,
) -> dict:
    return {
        "agent": agent,
        "severity": severity,
        "title": title,
        "detail": detail,
        "file": file,
        "line": line,
        "recommendation": recommendation,
    }


def _context_text(state: EngineeringState) -> str:
    blocks = []
    for item in state.get("context", [])[:6]:
        blocks.append(
            f"FILE: {item.get('path')} (line {item.get('start_line')})\n{item.get('text', '')}"
        )
    return "\n\n---\n\n".join(blocks)


async def _live_agent(llm, agent: str, instruction: str, state: EngineeringState) -> dict:
    structured = llm.with_structured_output(StructuredAgentResult)
    result = await structured.ainvoke(
        f"{instruction}\n\nTask: {state['task']}\n\nRepository context:\n{_context_text(state)}"
    )
    finding = result.finding.model_dump()
    finding["agent"] = agent
    return {"messages": [result.summary], "findings": [finding]}


async def retrieve_context(state: EngineeringState) -> dict:
    requested = Path(state.get("repository", ""))
    rag = RepositoryRAG(str(requested) if requested.exists() else None)
    context = await rag.retrieve(state["task"], limit=6)
    return {
        "context": context,
        "messages": [f"Indexed and retrieved {len(context)} repository chunks"],
    }


async def code_review_agent(state: EngineeringState) -> dict:
    llm = await get_llm()
    if not isinstance(llm, DemoLLM):
        return await _live_agent(llm, "Code Review", CODE_REVIEW_PROMPT, state)
    message = await llm.analyze("review", state["task"], state.get("context", []))
    return {
        "messages": [message],
        "findings": [
            _finding(
                "Code Review",
                "high",
                "Non-idempotent retry path",
                "The retry branch can execute a side effect twice after a network timeout.",
                "src/review_target.py",
                22,
                "Add an idempotency key and persist the operation result before acknowledging success.",
            )
        ],
    }


async def security_agent(state: EngineeringState) -> dict:
    llm = await get_llm()
    if not isinstance(llm, DemoLLM):
        return await _live_agent(llm, "Security", SECURITY_PROMPT, state)
    message = await llm.analyze("security", state["task"], state.get("context", []))
    return {
        "messages": [message],
        "findings": [
            _finding(
                "Security",
                "medium",
                "Unvalidated outbound target",
                "A user-controlled callback URL reaches the HTTP client without an allowlist.",
                "src/review_target.py",
                35,
                "Enforce HTTPS, block private network ranges, and use a domain allowlist.",
            )
        ],
    }


async def test_agent(state: EngineeringState) -> dict:
    llm = await get_llm()
    if not isinstance(llm, DemoLLM):
        return await _live_agent(llm, "Test Generation", TEST_PROMPT, state)
    message = await llm.analyze("tests", state["task"], state.get("context", []))
    return {
        "messages": [message],
        "findings": [
            _finding(
                "Test Generation",
                "low",
                "Missing timeout regression test",
                "The suite does not verify behavior when the upstream request times out after accepting work.",
                "tests/test_review_target.py",
                18,
                "Add a deterministic timeout test and assert only one side effect is committed.",
            )
        ],
    }


async def synthesize(state: EngineeringState) -> dict:
    findings = state.get("findings", [])
    high_risk = any(item.get("severity") in {"high", "critical"} for item in findings)
    summary = (
        f"ForgePilot completed a three-agent review with {len(findings)} actionable findings. "
        "The primary release risk is duplicate execution during retries; security hardening "
        "and regression tests are recommended before merge."
    )
    return {
        "summary": summary,
        "risk_score": 78 if high_risk else 42,
        "approval_required": high_risk,
    }
