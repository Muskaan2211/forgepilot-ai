from fastapi import APIRouter, Depends, HTTPException

from app.api.deps import current_identity
from app.services.state_store import state_store

router = APIRouter(prefix="/memory", tags=["memory"])


@router.get("")
async def recent_memory(identity=Depends(current_identity)):
    return {
        "namespace": identity.get("sub", "demo-user"),
        "items": state_store.recent_memories(),
        "backend": "redis-with-in-process-fallback",
    }


@router.get("/checkpoints/{run_id}")
async def checkpoint(run_id: str, identity=Depends(current_identity)):
    saved = await state_store.get_checkpoint(run_id)
    if saved is None:
        raise HTTPException(status_code=404, detail="Checkpoint not found")
    return saved
