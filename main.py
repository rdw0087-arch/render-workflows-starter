"""Render Workflows starter: researchAgent durable flow (zero external keys).

Shape per the render-workflows onboarding quickstart (Fast Path default):
  ctx.step (search) -> ctx.sleep -> ctx.invoke (child task: summarize)
  -> ctx.step (synthesize), with step retries and a catchable StepError
  fallback around the invoked child task.

research_agent is a Flow so each ctx.step checkpoints and retries
independently and the run survives a pause via ctx.sleep; summarize_sources
is a Task invoked via ctx.invoke so it runs as its own isolated run.
"""

import os

from render import FlowContext, Retry, TaskContext, Workflows
from render.workflows import StepError

app = Workflows()

RETRY = Retry(max_retries=2, wait_duration_ms=500, backoff_scaling=2.0)


def search_docs(topic: str) -> list[dict]:
    """Deterministic local stub data — no external calls, no API keys."""
    return [
        {"source": "docs", "note": f"Core concepts for {topic}"},
        {"source": "benchmarks", "note": f"Latency and replay profile for {topic}"},
    ]


@app.task(retry=RETRY)
def summarize_sources(ctx: TaskContext, topic: str, docs: list[dict]) -> list[str]:
    """Child task: runs as its own run when invoked from the flow."""
    return [f"[{d['source']}] {d['note']} ({topic})" for d in docs]


def fallback_points(topic: str) -> list[str]:
    return [f"Fallback notes for {topic}"]


def synthesize(topic: str, points: list[str]) -> dict:
    has_key = bool(os.environ.get("OPENAI_API_KEY") or os.environ.get("ANTHROPIC_API_KEY"))
    bullets = "\n".join(f"- {p}" for p in points)
    return {
        "topic": topic,
        "mode": "model-ready" if has_key else "zero-key-demo",
        "summary": f'Brief for "{topic}":\n{bullets}',
    }


@app.flow
async def research_agent(ctx: FlowContext, topic: str) -> dict:
    docs = await ctx.step("search_docs", search_docs, topic, retry=RETRY)

    # Bounded durable sleep (short, so the local run finishes quickly).
    await ctx.sleep("5s")

    try:
        points = await ctx.invoke(summarize_sources, topic, docs)
    except StepError:
        points = await ctx.step("fallback_points", fallback_points, topic)

    return await ctx.step("synthesize", synthesize, topic, points)


if __name__ == "__main__":
    app.start()
