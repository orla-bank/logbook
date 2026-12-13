---
id: CONNECT-4
title: Corrigir as lacunas do primeiro corte do runtime do Connect
product: connect
type: bug
status: doing
priority: p1
size: m
tags: [security]
repos: [connect-runtime]
modules: []
legacy: []
epic: ""
depends_on: []
owner: l-furquim
claims:
  - by: orchestrator
    session: connect-4-fixes
    front: ""
    until: "2026-12-13T17:34-03:00"
blocked_by: ""
reason: ""
evidence: []
created: 2026-12-13
updated: "2026-12-13T13:34-03:00"
---

## Objetivo

Fechar as falhas encontradas na entrega do CONNECT-3.

## Critério de aceite

- [ ] Execução que cai no meio da chamada não fica presa em `SENDING`: um reaper a leva para `UNKNOWN` e à consulta de estado
- [ ] A consulta de estado do `UNKNOWN` usa a entrada original guardada selada, não a mascarada
- [ ] Nenhum redirect é seguido em nenhum método (REQ-CON-009)
- [ ] Código do circuito aberto igual no SPEC e no catálogo de erros
- [ ] Testes de cada caso

## Contexto

- `services/connect-runtime/SPEC.md` REQ-CON-003, 009 e 011
- `docs/catalogs/errors-grpc-http.md`

## Handoffs
