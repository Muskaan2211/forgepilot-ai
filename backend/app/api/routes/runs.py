from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from app.api.deps import current_identity
from app.models.schemas import ApprovalRequest, RunCreate, RunResponse
from app.services.run_service import run_service

router = APIRouter(prefix="/runs", tags=["runs"])


@router.post("", response_model=RunResponse, status_code=202)
async def create_run(payload: RunCreate, identity=Depends(current_identity)) -> RunResponse:
    return await run_service.create(payload, identity.get("sub", "unknown"))


@router.get("", response_model=list[RunResponse])
async def list_runs(identity=Depends(current_identity)) -> list[RunResponse]:
    return run_service.list()


@router.get("/{run_id}", response_model=RunResponse)
async def get_run(run_id: str, identity=Depends(current_identity)) -> RunResponse:
    try:
        return run_service.get(run_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Run not found") from exc


@router.get("/{run_id}/stream")
async def stream_run(run_id: str, identity=Depends(current_identity)):
    try:
        run_service.get(run_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Run not found") from exc
    return StreamingResponse(
        run_service.stream(run_id),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@router.post("/{run_id}/approval", response_model=RunResponse)
async def approve_run(run_id: str, payload: ApprovalRequest, identity=Depends(current_identity)) -> RunResponse:
    try:
        return await run_service.approve(run_id, payload.decision)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Run not found") from exc
