import asyncio
from typing import Any

from app.agents.nodes import code_review_agent, retrieve_context, security_agent, synthesize, test_agent
from app.agents.state import EngineeringState

try:
    from langgraph.checkpoint.memory import InMemorySaver
    from langgraph.graph import END, START, StateGraph
except ImportError:
    InMemorySaver = None  # type: ignore[assignment,misc]
    StateGraph = None  # type: ignore[assignment,misc]
    START = "__start__"
    END = "__end__"


class FallbackEngineeringGraph:
    """Offline-compatible runner used only when LangGraph is not installed yet."""

    async def ainvoke(self, state: EngineeringState, config: dict[str, Any] | None = None) -> EngineeringState:
        current: EngineeringState = dict(state)
        retrieved = await retrieve_context(current)
        current.update(retrieved)
        branches = await asyncio.gather(
            code_review_agent(current),
            security_agent(current),
            test_agent(current),
        )
        findings = list(current.get("findings", []))
        messages = list(current.get("messages", []))
        for branch in branches:
            findings.extend(branch.get("findings", []))
            messages.extend(branch.get("messages", []))
        current["findings"] = findings
        current["messages"] = messages
        current.update(await synthesize(current))
        return current


def build_graph():
    if StateGraph is None or InMemorySaver is None:
        return FallbackEngineeringGraph()
    builder = StateGraph(EngineeringState)
    builder.add_node("retrieve_context", retrieve_context)
    builder.add_node("code_review", code_review_agent)
    builder.add_node("security", security_agent)
    builder.add_node("tests", test_agent)
    builder.add_node("synthesize", synthesize)
    builder.add_edge(START, "retrieve_context")
    builder.add_edge("retrieve_context", "code_review")
    builder.add_edge("retrieve_context", "security")
    builder.add_edge("retrieve_context", "tests")
    builder.add_edge(["code_review", "security", "tests"], "synthesize")
    builder.add_edge("synthesize", END)
    return builder.compile(checkpointer=InMemorySaver())


engineering_graph = build_graph()
