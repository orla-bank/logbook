---
id: BEACON-2
title: "beacon-parties sem worker do Temporal enquanto não tem workflow"
product: beacon
type: bug
status: ready
priority: p1
size: s
tags: []
repos: [beacon-parties]
modules: [parties]
legacy: [parties]
epic: ""
depends_on: []
owner: l-furquim
blocked_by: ""
reason: ""
evidence: []
created: "2026-12-13"
updated: "2026-12-14T00:30-03:00"
---

## Objetivo

O `beacon-parties` não sobe um worker do Temporal, porque não tem workflow, e os testes de integração voltam a passar.

## Critério de aceite

- [ ] `beacon-parties` depende só do que usa (sem `orla-workflows-worker` se não tem workflow)
- [ ] Os 10 testes de `PartiesFlowIT` passam
- [ ] `./mvnw verify` passa na `main`

## Contexto

- `docs/adr/0033-worker-do-temporal-em-deployment-proprio.md`
- Handoff do OCEAN-4

## Handoffs
