---
id: PLATFORM-4
title: Dar uma porta própria a cada serviço dividido no dev/services.yaml
product: platform
type: chore
status: doing
priority: p0
size: s
tags: []
repos: [dev, orla]
modules: []
legacy: []
epic: ""
depends_on: [OCEAN-3]
owner: l-furquim
claims:
  - by: orchestrator
    session: platform-4-ports
    front: ""
    until: "2026-12-13T16:12-03:00"
blocked_by: ""
reason: ""
evidence: []
created: 2026-12-13
updated: "2026-12-13T12:12-03:00"
---

## Objetivo

Acabar com as portas compartilhadas herdadas dos repositórios que guardavam mais de um serviço.

## Critério de aceite

- [ ] Cada serviço de `services/` tem porta própria no `dev/services.yaml`
- [ ] A tabela de portas do `07-platform` bate com o `services.yaml`
- [ ] Os SPECs dos serviços divididos citam a porta nova

## Contexto

- `docs/architecture/07-platform.md` (tabela de portas)
- `dev/SPEC.md`

## Handoffs
