---
id: SANDBOX-2
title: "Modo de atraso e timeout no simulador para os testes de conector"
product: sandbox
type: feature
status: ready
priority: p2
size: s
tags: []
repos: [sandbox-simulator]
modules: [simulator]
legacy: []
epic: ""
depends_on: []
owner: l-furquim
blocked_by: ""
reason: ""
evidence: []
created: "2026-12-13"
updated: "2026-12-13T23:00-03:00"
---

## Objetivo

O simulador consegue segurar a resposta de um endpoint por um tempo configurável, para os testes de conector cobrirem o timeout.

## Critério de aceite

- [ ] Atraso configurável por cenário (por cabeçalho ou dado de teste), sem afetar os outros cenários
- [ ] Cenário de timeout usado no teste de ponta a ponta do Connect
- [ ] Documentado no SPEC do simulador

## Contexto

- `sandbox-simulator/SPEC.md`
- `services/connect-runtime/SPEC.md` REQ-CON-007 (cenários de aprovação do conector)
- Lacuna apontada pelo CONNECT-3

## Handoffs
