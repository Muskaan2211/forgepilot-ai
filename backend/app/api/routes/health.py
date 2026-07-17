from fastapi import APIRouter
from app.config import settings
from app.models.schemas import HealthResponse

router = APIRouter(tags=["system"])


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse(
        status="ok",
        service=settings.app_name,
        version="1.0.0",
        mode="demo" if settings.demo_mode else "production",
        dependencies={"database": "configured", "redis": "optional", "tracing": "enabled"},
    )
