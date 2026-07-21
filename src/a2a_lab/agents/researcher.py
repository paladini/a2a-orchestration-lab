"""Researcher specialist — deterministic facts for learning A2A (no LLM required)."""

from __future__ import annotations

from a2a.types import AgentSkill

from a2a_lab.executor import TextAgentExecutor
from a2a_lab.server import build_agent_card, run_agent_server

HOST = "127.0.0.1"
PORT = 9101
URL = f"http://{HOST}:{PORT}"

# Tiny in-memory "knowledge base" so the first demo needs zero API keys.
KB = {
    "a2a": (
        "A2A (Agent2Agent) is an open protocol for agent discovery and "
        "task-oriented communication. Agents publish an Agent Card and "
        "exchange messages/tasks over JSON-RPC (or other bindings)."
    ),
    "mcp": (
        "MCP (Model Context Protocol) standardizes how one agent connects "
        "to tools and data sources. It is complementary to A2A: MCP is "
        "vertical (agent->tools), A2A is horizontal (agent<->agent)."
    ),
    "orchestration": (
        "Agent orchestration is the control plane that routes work across "
        "specialist agents: discover capabilities, delegate tasks, collect "
        "artifacts, and decide next steps under failure/budget constraints."
    ),
}


async def research(query: str) -> str:
    q = query.lower()
    hits = [text for key, text in KB.items() if key in q]
    if not hits:
        hits = [
            "No local KB hit. In a vertical system you would call search/RAG here.",
            f"Raw query echoed for debugging: {query!r}",
        ]
    bullets = "\n".join(f"- {h}" for h in hits)
    return f"# Research notes\n\nTopic: {query.strip()}\n\n{bullets}\n"


def main() -> None:
    skill = AgentSkill(
        id="research",
        name="Research",
        description="Return short research notes about a topic from a local KB.",
        input_modes=["text/plain"],
        output_modes=["text/plain"],
        tags=["research", "specialist"],
        examples=["What is A2A?", "Explain MCP vs A2A"],
    )
    card = build_agent_card(
        name="Researcher Agent",
        description="Specialist that gathers research notes (lab stub, no LLM).",
        url=URL,
        skills=[skill],
    )
    run_agent_server(
        host=HOST,
        port=PORT,
        agent_card=card,
        agent_executor=TextAgentExecutor(research),
    )


if __name__ == "__main__":
    main()
