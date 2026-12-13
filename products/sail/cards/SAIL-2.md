---
id: SAIL-2
title: Contratos do BIN e do card-vault no apis
product: sail
type: feature
status: review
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
    until: "2026-12-13T16:23-03:00"
blocked_by: ""
reason: ""
evidence: [https://github.com/orla-bank/apis/pull/1]
created: 2026-12-13
updated: "2026-12-13T12:23-03:00"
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

### 2026-12-13T12:23-03:00 · sail-2-contracts · orchestrator
- Feito: contratos do SAIL-2 no `apis` (https://github.com/orla-bank/apis/pull/1) e chamadores adaptados só para compilar, em PRs ligados: platform-card-vault#1, coral-cards#1, sail-acquiring#1, channel-network#1 (todos na branch `feat/sail-2-bin-contracts`).
- Estado: PRs abertos, esperando revisão e merge juntos. `buf lint`, `consumers-check` e `callers-check` passam. `buf breaking` falha só nas quebras intencionais do `v1`, listadas no PR do `apis`. O `verify` de cada serviço passa.
- Decisões: números de campo antigos ficam `reserved`, não são reaproveitados. `card.bin-table.pull` é o evento `rails.card.bin_table.received`, que ganhou faixa, emissor, tipo, produto, país e `legal_entity_id`. `GetCardEncryptionKey` do card-vault fica com `callers` `acquiring` e `cards`, com o domínio pelo chamador. `TranslateToZone` on-us e `cvv_data` falham fechado (`TODO SAIL-3`).
- Próximo passo: SAIL-3 monta o pipeline no `acquiring` (ClassifyPan → card_bins → ClassifyCard(bin) → TranslateToZone), consome o arquivo de BINs (com `consumers.yaml`) e reativa os 61 testes `@Disabled` do `AcquiringIT`. CORAL-2 decide se o on-us casa o BIN por prefixo ou por igualdade, e confere o CVV on-us.
- Não fazer: não fazer merge do sail-acquiring#1 sem o SAIL-3, porque toda venda é recusada até lá. Não instalar o `apis` 0.1.0 no `~/.m2` compartilhado: usei um `maven.repo.local` separado.
