from operator import add
from typing import Annotated, Any, TypedDict


class EngineeringState(TypedDict, total=False):
    run_id: str
    repository: str
    task: str
    branch: str
    context: list[dict[str, Any]]
    findings: Annotated[list[dict[str, Any]], add]
    messages: Annotated[list[str], add]
    summary: str
    risk_score: int
    approval_required: bool
    metrics: dict[str, Any]
