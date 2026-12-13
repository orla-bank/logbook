---
id: CORAL-2
title: cards responde card.issuer.classify e deixa de montar o network_pan_block
product: coral
type: feature
status: doing
priority: p1
size: s
tags: [contract]
repos: [coral-cards]
modules: [cards]
legacy: [cards]
epic: ""
depends_on: [SAIL-2]
owner: l-furquim
claims:
  - by: orchestrator
    session: coral-2-onus
    front: ""
    until: "2026-12-13T16:37-03:00"
blocked_by: "Dúvida para o dono: o on-us casa o BIN com card_products.bin por prefixo (como o SAIL-2 deixou) ou exato?"
reason: ""
evidence: []
created: 2026-12-13
updated: "2026-12-13T12:37-03:00"
---

## Objetivo

Ajustar o `cards` ao contrato novo: ele só diz se o BIN é de um emissor do tenant.

## Critério de aceite

- [ ] `card.classify` renomeado para `card.issuer.classify` no serviço
- [ ] Montagem do `network_pan_block` removida do `cards`
- [ ] `external_card_bins` removida
- [ ] Testes do classify com tenant que tem e que não tem o BIN

## Contexto

- `services/coral-cards/SPEC.md` REQ-CRD-024 e 026
- `services/sail-acquiring/docs/adr/0021-emissor-pela-tabela-de-bins-e-coral-opcional.md`

## Handoffs
