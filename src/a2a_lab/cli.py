"""CLI entrypoints for the A2A orchestration lab."""

from __future__ import annotations

import argparse
import asyncio
import subprocess
import sys
import time
from pathlib import Path

import httpx
from a2a.client import A2ACardResolver, ClientConfig, create_client
from a2a.helpers import get_stream_response_text, new_text_message
from a2a.types import Role, SendMessageRequest

ROOT = Path(__file__).resolve().parents[2]
ORCHESTRATOR_URL = "http://127.0.0.1:9100"
AGENTS = ("researcher", "writer", "orchestrator")


def _python() -> str:
    return sys.executable


def cmd_agent(name: str) -> None:
    mod = f"a2a_lab.agents.{name}"
    raise SystemExit(subprocess.call([_python(), "-m", mod], cwd=ROOT))


def _wait_ready(url: str, timeout_s: float = 15.0) -> None:
    deadline = time.time() + timeout_s
    card_url = f"{url.rstrip('/')}/.well-known/agent-card.json"
    last_err: Exception | None = None
    while time.time() < deadline:
        try:
            r = httpx.get(card_url, timeout=1.0)
            if r.status_code == 200:
                return
        except Exception as exc:  # noqa: BLE001
            last_err = exc
        time.sleep(0.2)
    raise RuntimeError(f"Agent not ready at {url}: {last_err}")


async def _ask_orchestrator(prompt: str) -> str:
    async with httpx.AsyncClient(timeout=60.0) as httpx_client:
        resolver = A2ACardResolver(httpx_client=httpx_client, base_url=ORCHESTRATOR_URL)
        card = await resolver.get_agent_card()

    client = await create_client(agent=card, client_config=ClientConfig(streaming=False))
    try:
        request = SendMessageRequest(
            message=new_text_message(prompt, role=Role.ROLE_USER)
        )
        chunks: list[str] = []
        async for chunk in client.send_message(request):
            text = get_stream_response_text(chunk).strip()
            if text:
                chunks.append(text)
        return max(chunks, key=len) if chunks else "(no response)"
    finally:
        await client.close()


def cmd_demo(prompt: str) -> None:
    """Start the three agents, run one orchestration, then shut down."""
    procs: list[subprocess.Popen] = []
    try:
        for name in AGENTS:
            procs.append(
                subprocess.Popen(  # noqa: S603
                    [_python(), "-m", f"a2a_lab.agents.{name}"],
                    cwd=ROOT,
                )
            )

        _wait_ready("http://127.0.0.1:9101")
        _wait_ready("http://127.0.0.1:9102")
        _wait_ready(ORCHESTRATOR_URL)

        print(f"\n[demo] asking orchestrator: {prompt!r}\n")
        result = asyncio.run(_ask_orchestrator(prompt))
        print(result)
        print("\n[demo] ok — press Ctrl+C next time to interrupt a long run")
    finally:
        for p in procs:
            p.terminate()
        for p in procs:
            try:
                p.wait(timeout=5)
            except subprocess.TimeoutExpired:
                p.kill()


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="a2a-lab",
        description="Learning lab for A2A + multi-agent orchestration",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    run_p = sub.add_parser("run", help="Run a single agent server")
    run_p.add_argument("agent", choices=AGENTS)

    demo_p = sub.add_parser("demo", help="Boot the stack and run one end-to-end task")
    demo_p.add_argument(
        "prompt",
        nargs="?",
        default="Explain A2A and how it relates to MCP",
        help="Topic sent to the orchestrator",
    )

    args = parser.parse_args(argv)
    if args.command == "run":
        cmd_agent(args.agent)
    elif args.command == "demo":
        cmd_demo(args.prompt)
    else:
        parser.error(f"unknown command: {args.command}")


if __name__ == "__main__":
    main()
