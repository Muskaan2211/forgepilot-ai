from mcp.server.fastmcp import FastMCP
from app.services.rag_service import RepositoryRAG

mcp = FastMCP("ForgePilot Engineering Tools", json_response=True, host="0.0.0.0", port=8001)


@mcp.tool()
async def search_repository(query: str, limit: int = 5) -> list[dict]:
    """Search the indexed engineering repository for relevant code context."""
    return await RepositoryRAG().retrieve(query, limit=limit)


@mcp.tool()
def explain_release_gate(faithfulness: float, context_precision: float) -> dict:
    """Evaluate whether retrieval quality is strong enough for a release."""
    threshold = 0.80
    passed = faithfulness >= threshold and context_precision >= threshold
    return {"decision": "pass" if passed else "block", "threshold": threshold}


@mcp.resource("forgepilot://architecture")
def architecture() -> str:
    return "Next.js dashboard -> FastAPI API -> LangGraph agents -> PostgreSQL/pgvector + Redis -> OpenTelemetry/Jaeger"


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
