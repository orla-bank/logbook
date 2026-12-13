---
id: GAUGE-2
title: Score externo no orçamento do cartão e postura padrão de fraud.assess e limits.check
product: gauge
type: decision
status: doing
priority: p1
size: s
tags: [needs-decision, security]
repos: [gauge-rules]
modules: [rules]
legacy: []
epic: ""
depends_on: []
owner: l-furquim
claims:
  - by: orchestrator
    session: decisions-recorder
    front: ""
    until: "2026-12-13T16:44-03:00"
blocked_by: ""
reason: ""
evidence: []
created: 2026-12-13
updated: "2026-12-13T12:44-03:00"
---

## Objetivo

Decidir como o score externo `fraud.score@1` cabe no orçamento de 80 ms da autorização de cartão e se a postura padrão é OPEN ou CLOSED.

## Critério de aceite

- [ ] Decisão tomada pelo dono do projeto
- [ ] ADR registrada como Accepted, ou a Proposed atualizada
- [ ] Cards que dependem dela ajustados

## Contexto

- `services/gauge-rules/docs/adr/0014-motor-de-fraude-personalizavel-pelo-tenant.md`
- `docs/adr/0039-postura-e-orcamento-de-tempo-por-binding.md`

## Handoffs
