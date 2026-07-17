import pytest
from app.agents.graph import engineering_graph


@pytest.mark.asyncio
async def test_multi_agent_graph_returns_findings():
    result = await engineering_graph.ainvoke(
        {"run_id": "test", "repository": "sample-repo", "task": "Review retry handling and generate tests", "branch": "main", "findings": [], "messages": []},
        config={"configurable": {"thread_id": "test-thread"}},
    )
    assert len(result["findings"]) == 3
    assert result["approval_required"] is True
    assert "three-agent" in result["summary"]
