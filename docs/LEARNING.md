# Learning path

Roteiro curto para usar este lab como estudo de agentes autônomos e sistemas verticais.

## Semana 1 — Protocolo A2A

1. Rode `uv run a2a-lab demo` e leia a saída do orquestrador.
2. Abra os Agent Cards no browser (portas 9100–9102).
3. Leia, nesta ordem:
   - `src/a2a_lab/server.py` — como um agente vira servidor A2A
   - `src/a2a_lab/executor.py` — lifecycle de task
   - `src/a2a_lab/agents/orchestrator.py` — cliente A2A + delegação
4. Experimente: mude a KB em `researcher.py` e rode o demo de novo.

**Perguntas para responder com suas palavras**

- O que um Agent Card anuncia?
- Qual a diferença entre *message* e *task* no fluxo?
- Por que o orquestrador não precisa importar o código do researcher?

## Semana 2 — Orquestração

Ideias de exercícios (PRs bem-vindos):

- [ ] Roteamento condicional (`research only` vs `full pipeline`)
- [ ] Retry + timeout por especialista
- [ ] Budget simples (máx. N chamadas A2A por request)
- [ ] Cancelamento de task (`cancel` no executor)
- [ ] Log estruturado de cada hop (trace id)

## Semana 3 — Vertical real (ainda pequeno)

Escolha **um** domínio e troque os stubs:

| Vertical | Researcher vira… | Writer vira… |
|----------|------------------|--------------|
| Coding | grep/tests no repo | PR description |
| Support | busca em docs | resposta ao usuário |
| Research | web/RAG | memo executivo |

Adicione MCP só quando um especialista precisar de tools externas — mantenha A2A na borda entre agentes.

## Semana 4 — Lacunas de produção

Para cada item, implemente a menor prova possível neste repo:

1. **Checkpoint** — retomar uma task após kill do processo
2. **Capabilities** — writer não pode chamar a rede; researcher pode
3. **Identity** — orchestrator autentica especialistas (mesmo que seja um token estático)
4. **Shared context** — glossário único usado pelos dois especialistas

Se um experimento for útil, documente o *trade-off* no README — não só o happy path.

## Leituras

- Spec / overview A2A: https://a2a-protocol.org/
- SDK Python: https://github.com/a2aproject/a2a-python
- Samples oficiais: https://github.com/a2aproject/a2a-samples
- MCP (camada vertical de tools): https://modelcontextprotocol.io/
