from datetime import UTC, datetime
from fastapi import APIRouter, Depends
from app.api.deps import current_identity
from app.models.schemas import RepositorySummary
from app.services.rag_service import RepositoryRAG

router = APIRouter(prefix="/repositories", tags=["repositories"])


@router.get("", response_model=list[RepositorySummary])
async def repositories(identity=Depends(current_identity)) -> list[RepositorySummary]:
    chunks = await RepositoryRAG().index()
    files = len({item.path for item in chunks})
    return [RepositorySummary(
        name="sample-repo",
        full_name="forgepilot/sample-repo",
        language="Python",
        branch="main",
        files_indexed=files,
        chunks=len(chunks),
        last_indexed=datetime.now(UTC),
        health="healthy",
    )]
