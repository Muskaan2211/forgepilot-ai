from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import ORJSONResponse
try:
    from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
except ImportError:
    FastAPIInstrumentor = None  # type: ignore[assignment,misc]
from app.api.routes import analytics, auth, health, memory, repositories, runs
from app.config import settings
from app.core.database import init_db
from app.core.telemetry import configure_telemetry


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_telemetry()
    await init_db()
    yield


app = FastAPI(
    title="ForgePilot AI API",
    description="Production-style multi-agent engineering assistant with RAG, evaluation, memory, tracing, and approvals.",
    version="1.0.0",
    default_response_class=ORJSONResponse,
    docs_url="/api/docs",
    redoc_url=None,
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(health.router, prefix=settings.api_prefix)
app.include_router(auth.router, prefix=settings.api_prefix)
app.include_router(runs.router, prefix=settings.api_prefix)
app.include_router(analytics.router, prefix=settings.api_prefix)
app.include_router(repositories.router, prefix=settings.api_prefix)
app.include_router(memory.router, prefix=settings.api_prefix)
if FastAPIInstrumentor is not None:
    FastAPIInstrumentor.instrument_app(app)


@app.get("/")
async def root():
    return {"service": settings.app_name, "dashboard": settings.frontend_url, "api_docs": "/api/docs"}
