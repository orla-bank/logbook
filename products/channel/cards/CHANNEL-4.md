---
id: CHANNEL-4
title: "Ajustes do evento da tabela de BINs"
product: channel
type: chore
status: ready
priority: p2
size: s
tags: [contract]
repos: [channel-network, apis]
modules: []
legacy: []
epic: ""
depends_on: []
owner: l-furquim
blocked_by: ""
reason: ""
evidence: []
created: "2026-12-13"
updated: "2026-12-13T23:30-03:00"
---

## Objetivo

Fechar as pendências deixadas pelo CHANNEL-2.

## Critério de aceite

- [ ] O simulador serve um arquivo de BINs por bandeira no formato provisório (`sandbox-simulator`, repo de outro produto; mexer só no cenário de BIN)
- [ ] O evento da tabela de BINs leva o `legal_entity_id` correto
- [ ] `consumers.yaml` do `apis` lista o `acquiring` como consumidor, não o `cards`

## Contexto

- `services/channel-network/SPEC.md`
- `sandbox-simulator/SPEC.md`
- `apis/consumers.yaml`

## Handoffs
