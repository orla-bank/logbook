---
id: PLATFORM-8
title: Confirmar o REQ-ORG-021 e os códigos de erro das dependências entre produtos
product: platform
type: decision
status: doing
priority: p1
size: s
tags: [needs-decision]
repos: [platform-organizations]
modules: [organizations]
legacy: []
epic: ""
depends_on: []
owner: l-furquim
claims:
  - by: orchestrator
    session: decisions-recorder
    front: ""
    until: "2026-12-13T16:42-03:00"
blocked_by: ""
reason: ""
evidence: []
created: 2026-12-13
updated: "2026-12-13T12:42-03:00"
---

## Objetivo

Decidir se cancelar um produto de que outro depende é recusado e confirmar `PRODUCT_DEPENDENCY_MISSING` e `PRODUCT_REQUIRED_BY_OTHER`.

## Critério de aceite

- [ ] Decisão tomada pelo dono do projeto
- [ ] ADR registrada como Accepted, ou a Proposed atualizada
- [ ] Cards que dependem dela ajustados

## Contexto

- `services/platform-organizations/SPEC.md` REQ-ORG-021
- `docs/catalogs/errors-grpc-http.md`

## Handoffs
