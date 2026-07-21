# A2A Orchestration Lab

Laboratório open-source para **aprender** o protocolo [Agent2Agent (A2A)](https://a2a-protocol.org/) e orquestração multi-agente — sem fingir ser “o Docker dos agentes”.

Foco: sistemas verticais simples (pipeline research → write), discovery via Agent Card, e delegação real sobre A2A.

## O que tem aqui

Três agentes locais, cada um em seu processo/porta:

| Agente | Porta | Papel |
|--------|-------|--------|
| **Orchestrator** | `9100` | Descobre especialistas, delega, agrega |
| **Researcher** | `9101` | Notas de pesquisa (KB local, sem LLM) |
| **Writer** | `9102` | Formata um brief (determinístico, sem LLM) |

Sem API keys no dia 1. O protocolo A2A é o ponto — depois você troca os stubs por LLMs/MCP.

```text
você ──A2A──▶ orchestrator ──A2A──▶ researcher
                      │
                      └──A2A──▶ writer
```

## Quick start

Requisitos: Python 3.12+ e [uv](https://github.com/astral-sh/uv).

```bash
git clone https://github.com/paladini/a2a-orchestration-lab.git
cd a2a-orchestration-lab
uv sync
uv run a2a-lab demo "Explain A2A and how it relates to MCP"
```

Isso sobe os 3 agentes, manda uma task ao orquestrador e desliga.

### Rodar agentes separados (3 terminais)

```bash
uv run a2a-lab run researcher
uv run a2a-lab run writer
uv run a2a-lab run orchestrator
```

Agent Cards:

- http://127.0.0.1:9100/.well-known/agent-card.json
- http://127.0.0.1:9101/.well-known/agent-card.json
- http://127.0.0.1:9102/.well-known/agent-card.json

## Por que agentes sem LLM?

Para isolar o aprendizado:

1. **Discovery** — Agent Card
2. **Task lifecycle** — submitted → working → completed/failed
3. **Delegação** — orquestrador como cliente A2A dos especialistas
4. **Pipeline vertical** — research → write como sistema mínimo

LLM/MCP entram depois (ver [docs/LEARNING.md](docs/LEARNING.md)).

## Escopo (honesto)

Isto é um **lab de aprendizado**, não um runtime de produção. De propósito **não** resolve ainda:

- lifecycle portátil (pause/resume/checkpoint)
- capability tokens / sandbox forte
- identidade e trust multi-vendor
- budgets e audit como primitivo
- contexto de negócio governado

Esses são os buracos reais do ecossistema — bons próximos experimentos neste repo.

## Referências

- [A2A Python SDK](https://github.com/a2aproject/a2a-python)
- [A2A samples](https://github.com/a2aproject/a2a-samples)
- [MCP](https://modelcontextprotocol.io/) (complementar: agent → tools)

## License

MIT
