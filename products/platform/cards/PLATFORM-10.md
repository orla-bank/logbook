---
id: PLATFORM-10
title: Aprovação PCI para dois domínios de chave no mesmo deploy do card-vault
product: platform
type: decision
status: doing
priority: p1
size: s
tags: [needs-decision, security, regulatory]
repos: [platform-card-vault]
modules: [card-vault]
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

Confirmar se o `card-vault` pode ter as chaves do adquirente e do emissor no mesmo deploy, separadas por domínio.

## Critério de aceite

- [ ] Decisão tomada pelo dono do projeto
- [ ] ADR registrada como Accepted, ou a Proposed atualizada
- [ ] Cards que dependem dela ajustados

## Contexto

- `services/platform-card-vault/SPEC.md` REQ-HSM-019 e 020
- `services/sail-acquiring/docs/adr/0021-emissor-pela-tabela-de-bins-e-coral-opcional.md`

## Handoffs
