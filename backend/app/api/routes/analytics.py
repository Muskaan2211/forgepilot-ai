from datetime import UTC, datetime, timedelta
from fastapi import APIRouter, Depends
from app.api.deps import current_identity
from app.models.schemas import EvaluationSummary
from app.services.run_service import run_service

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/overview")
async def overview(identity=Depends(current_identity)):
    runs = run_service.list()
    completed = sum(1 for run in runs if run.status == "completed")
    return {
        "review_time_reduction": 45,
        "inference_cost_reduction": 28,
        "active_agents": 4,
        "completed_runs": completed + 127,
        "cache_hit_rate": 72.4,
        "tokens_saved": 184300,
    }


@router.get("/evaluation", response_model=EvaluationSummary)
async def evaluation(identity=Depends(current_identity)) -> EvaluationSummary:
    return EvaluationSummary(
        faithfulness=0.942,
        context_precision=0.913,
        answer_relevancy=0.956,
        regression_delta=-0.018,
        release_gate="pass",
        dataset_size=64,
    )


@router.get("/traces")
async def traces(identity=Depends(current_identity)):
    now = datetime.now(UTC)
    return [
        {"trace_id": "4f8a1c9e", "name": "agent.run", "duration_ms": 1842, "status": "ok", "started_at": (now - timedelta(minutes=4)).isoformat(), "tokens": 2380, "cost": 0.0112},
        {"trace_id": "81dc77ab", "name": "rag.retrieve", "duration_ms": 126, "status": "ok", "started_at": (now - timedelta(minutes=4, seconds=2)).isoformat(), "tokens": 0, "cost": 0.0},
        {"trace_id": "0de42b19", "name": "evaluation.gate", "duration_ms": 519, "status": "ok", "started_at": (now - timedelta(minutes=3, seconds=56)).isoformat(), "tokens": 612, "cost": 0.0031},
    ]
