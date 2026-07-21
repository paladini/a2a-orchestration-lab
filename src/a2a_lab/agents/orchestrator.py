"""Orchestrator — discovers specialists via Agent Cards and delegates over A2A."""

from __future__ import annotations

import httpx
from a2a.client import A2ACardResolver, ClientConfig, create_client
from a2a.helpers import get_stream_response_text, new_text_message
from a2a.types import AgentSkill, Role, SendMessageRequest

from a2a_lab.executor import TextAgentExecutor
from a2a_lab.server import build_agent_card, run_agent_server

HOST = "127.0.0.1"
PORT = 9100
URL = f"http://{HOST}:{PORT}"

RESEARCHER_URL = "http://127.0.0.1:9101"
WRITER_URL = "http://127.0.0.1:9102"


async def _call_agent(base_url: str, text: str) -> str:
    """Resolve Agent Card → create A2A client → send message → collect text artifacts."""
    async with httpx.AsyncClient(timeout=30.0) as httpx_client:
        resolver = A2ACardResolver(httpx_client=httpx_client, base_url=base_url)
        card = await resolver.get_agent_card()

    config = ClientConfig(streaming=False)
    client = await create_client(agent=card, client_config=config)
    try:
        message = new_text_message(text, role=Role.ROLE_USER)
        request = SendMessageRequest(message=message)
        chunks: list[str] = []
        async for chunk in client.send_message(request):
            extracted = get_stream_response_text(chunk).strip()
            if extracted:
                chunks.append(extracted)
        # Prefer the richest chunk (usually the completed task with artifacts).
        if not chunks:
            return "(empty response from specialist)"
        return max(chunks, key=len)
    finally:
        await client.close()

async def orchestrate(query: str) -> str:
    """Naive vertical pipeline: research → write brief.

    This is intentionally simple. Real systems add routing, retries, budgets,
    human-in-the-loop, and durable task state.
    """
    q = query.strip()
    if not q:
        return "Send a topic, e.g. 'Explain A2A and MCP'."

    research = await _call_agent(RESEARCHER_URL, q)
    brief = await _call_agent(WRITER_URL, research)

    return (
        "## Orchestrator result\n\n"
        f"**User:** {q}\n\n"
        "### Step 1 - Researcher (A2A)\n"
        f"{research}\n\n"
        "### Step 2 - Writer (A2A)\n"
        f"{brief}\n"
    )


def main() -> None:
    skill = AgentSkill(
        id="orchestrate",
        name="Orchestrate",
        description="Delegate a topic to researcher + writer specialists over A2A.",
        input_modes=["text/plain"],
        output_modes=["text/plain"],
        tags=["orchestrator", "a2a"],
        examples=["Explain A2A", "What is agent orchestration?"],
    )
    card = build_agent_card(
        name="Orchestrator Agent",
        description="Routes work to specialist agents using the A2A protocol.",
        url=URL,
        skills=[skill],
    )
    run_agent_server(
        host=HOST,
        port=PORT,
        agent_card=card,
        agent_executor=TextAgentExecutor(orchestrate),
    )


if __name__ == "__main__":
    main()
