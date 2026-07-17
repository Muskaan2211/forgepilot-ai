from __future__ import annotations

from app.config import settings


async def run_live_ragas(query: str, contexts: list[dict], answer: str) -> dict[str, float | str]:
    """Run optional live RAGAS metrics when the eval extra and an LLM key are configured.

    The default application path stays deterministic so the portfolio can be run without
    paid credentials. This adapter is deliberately imported only when live evaluation is enabled.
    """
    from ragas.llms import llm_factory
    from ragas.metrics.collections import AspectCritic

    llm = llm_factory(settings.openai_model)
    context_text = "\n\n".join(item.get("text", "") for item in contexts)
    sample = {
        "user_input": query,
        "response": answer,
        "retrieved_contexts": [context_text],
    }
    definitions = {
        "faithfulness": "The response contains only claims supported by the retrieved repository context.",
        "context_precision": "The retrieved context is focused and directly useful for the engineering task.",
        "answer_relevancy": "The response directly addresses the requested engineering analysis.",
    }
    scores: dict[str, float | str] = {"engine": "ragas-0.4"}
    for name, definition in definitions.items():
        metric = AspectCritic(name=name, definition=definition, llm=llm)
        result = await metric.ascore(**sample)
        scores[name] = float(result.value)
    scores["release_gate"] = "pass" if min(float(scores["faithfulness"]), float(scores["context_precision"])) >= 0.8 else "block"
    return scores
