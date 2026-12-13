---
id: SAIL-3
title: Classificar o emissor pela tabela card_bins no sail-acquiring
product: sail
type: feature
status: doing
priority: p1
size: m
tags: [security]
repos: [sail-acquiring]
modules: [acquiring]
legacy: [acquiring]
epic: ""
depends_on: [SAIL-2, CHANNEL-2]
owner: l-furquim
claims:
  - by: orchestrator
    session: sail-3-bin-table
    front: ""
    until: "2026-12-13T17:34-03:00"
blocked_by: ""
reason: ""
evidence: []
created: 2026-12-13
updated: "2026-12-13T13:34-03:00"
---

## Objetivo

O `acquiring` identifica o emissor sozinho e só pergunta ao Coral para decidir o on-us.

## Critério de aceite

- [ ] Tabela `card_bins` carregada por `card.bin-table.pull`
- [ ] `card.issuer.classify` chamado só com o Coral habilitado e só para o on-us
- [ ] Com o `cards` ausente ou fora do ar antes do roteamento, a venda vai pela bandeira
- [ ] `network_pan_block` do off-us montado pelo `TranslateToZone`
- [ ] Testes do roteamento on-us e off-us

## Contexto

- `services/sail-acquiring/docs/adr/0021-emissor-pela-tabela-de-bins-e-coral-opcional.md`
- `services/sail-acquiring/SPEC.md` REQ-ACQ-034 e 035

## Handoffs
