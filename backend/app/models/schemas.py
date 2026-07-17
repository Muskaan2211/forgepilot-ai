from datetime import datetime
from typing import Any, Literal
from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str
    service: str
    version: str
    mode: str
    dependencies: dict[str, str]


class DemoLoginRequest(BaseModel):
    display_name: str = Field(default="Demo Engineer", min_length=2, max_length=80)


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict[str, Any]


class RunCreate(BaseModel):
    repository: str = Field(default="sample-repo", min_length=2, max_length=500)
    task: str = Field(min_length=10, max_length=2000)
    branch: str = Field(default="main", max_length=120)
    approval_mode: Literal["auto", "manual"] = "manual"
    agents: list[Literal["review", "security", "tests"]] = Field(
        default_factory=lambda: ["review", "security", "tests"]
    )


class AgentFinding(BaseModel):
    agent: str
    severity: Literal["info", "low", "medium", "high", "critical"]
    title: str
    detail: str
    file: str | None = None
    line: int | None = None
    recommendation: str


class RunEvent(BaseModel):
    id: str
    run_id: str
    type: str
    title: str
    message: str
    timestamp: datetime
    agent: str | None = None
    progress: int = 0
    payload: dict[str, Any] = Field(default_factory=dict)


class RunResponse(BaseModel):
    id: str
    repository: str
    task: str
    branch: str
    status: str
    progress: int
    approval_mode: str
    created_at: datetime
    updated_at: datetime
    findings: list[AgentFinding] = Field(default_factory=list)
    metrics: dict[str, Any] = Field(default_factory=dict)
    summary: str = ""


class ApprovalRequest(BaseModel):
    decision: Literal["approve", "reject"]
    note: str = Field(default="", max_length=500)


class EvaluationSummary(BaseModel):
    faithfulness: float
    context_precision: float
    answer_relevancy: float
    regression_delta: float
    release_gate: Literal["pass", "warn", "block"]
    dataset_size: int


class RepositorySummary(BaseModel):
    name: str
    full_name: str
    language: str
    branch: str
    files_indexed: int
    chunks: int
    last_indexed: datetime
    health: str
