---
id: PLATFORM-9
title: Identidade do chamador por RPC no Istio ambient
product: platform
type: decision
status: doing
priority: p1
size: s
tags: [needs-decision, security]
repos: [platform, deploy]
modules: []
legacy: []
epic: ""
depends_on: []
owner: l-furquim
claims:
  - by: orchestrator
    session: decisions-recorder
    front: ""
    until: "2026-12-13T16:43-03:00"
blocked_by: ""
reason: ""
evidence: []
created: 2026-12-13
updated: "2026-12-13T12:43-03:00"
---

## Objetivo

Decidir se a autorização por RPC usa waypoint ou só a identidade do par de serviços. Bloqueia a saída do Linkerd.

## Critério de aceite

- [ ] Decisão tomada pelo dono do projeto
- [ ] ADR registrada como Accepted, ou a Proposed atualizada
- [ ] Cards que dependem dela ajustados

## Contexto

- `docs/adr/0036-istio-ambient-no-lugar-do-linkerd.md`
- `docs/catalogs/callers.md`
- `docs/catalogs/security.md`

## Handoffs
