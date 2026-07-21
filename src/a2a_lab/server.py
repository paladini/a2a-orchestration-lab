"""Shared helpers for spinning up A2A agent servers."""

from __future__ import annotations

from collections.abc import Sequence

import uvicorn
from a2a.server.agent_execution import AgentExecutor
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import (
    AgentCapabilities,
    AgentCard,
    AgentInterface,
    AgentSkill,
)
from starlette.applications import Starlette


def build_agent_card(
    *,
    name: str,
    description: str,
    url: str,
    skills: Sequence[AgentSkill],
    version: str = "0.1.0",
) -> AgentCard:
    return AgentCard(
        name=name,
        description=description,
        version=version,
        default_input_modes=["text/plain"],
        default_output_modes=["text/plain"],
        capabilities=AgentCapabilities(streaming=True),
        supported_interfaces=[
            AgentInterface(
                protocol_binding="JSONRPC",
                url=url,
                protocol_version="1.0",
            )
        ],
        skills=list(skills),
    )


def run_agent_server(
    *,
    host: str,
    port: int,
    agent_card: AgentCard,
    agent_executor: AgentExecutor,
) -> None:
    """Serve one A2A agent over JSON-RPC + Agent Card discovery."""
    base_url = f"http://{host}:{port}"
    # Keep the card URL aligned with the actual bind address.
    agent_card.supported_interfaces[0].url = base_url

    request_handler = DefaultRequestHandler(
        agent_executor=agent_executor,
        task_store=InMemoryTaskStore(),
        agent_card=agent_card,
    )

    routes = []
    routes.extend(create_agent_card_routes(agent_card))
    routes.extend(create_jsonrpc_routes(request_handler, "/"))
    app = Starlette(routes=routes)

    print(f"[a2a-lab] starting {agent_card.name} on {base_url}")
    print(f"[a2a-lab] agent card: {base_url}/.well-known/agent-card.json")
    uvicorn.run(app, host=host, port=port, log_level="warning")
