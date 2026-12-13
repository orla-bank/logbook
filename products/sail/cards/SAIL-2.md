---
id: SAIL-2
title: Contratos do BIN e do card-vault no apis
product: sail
type: feature
status: doing
priority: p1
size: m
tags: [contract, security]
repos: [apis]
modules: [acquiring, card-vault]
legacy: []
epic: ""
depends_on: [OCEAN-3]
owner: l-furquim
claims:
  - by: orchestrator
    session: sail-2-contracts
    front: ""
    until: "2026-12-13T16:06-03:00"
blocked_by: ""
reason: ""
evidence: []
created: 2026-12-13
updated: "2026-12-13T12:06-03:00"
---

## Objetivo

Mudar no `apis` os contratos que deixam o Sail independente do Coral.

## Critério de aceite

- [ ] `card.bin-table.pull` e `card.issuer.classify` definidos
- [ ] `TranslateToZone` no `card-vault`, no domínio de chave do adquirente
- [ ] `card.checkout.seal`, `card.encryption-key.get` e `VerifySealedCard` removidos, com todos os chamadores no mesmo PR
- [ ] `buf lint` e `buf breaking` passando, mudando o `v1` (nada em produção)

## Contexto

- `services/sail-acquiring/docs/adr/0021-emissor-pela-tabela-de-bins-e-coral-opcional.md`
- `services/platform-card-vault/SPEC.md` REQ-HSM-019 e 020
- `docs/adr/0010-contratos-em-protobuf-no-apis.md`

## Handoffs
