---
id: CORAL-2
title: cards responde card.issuer.classify e deixa de montar o network_pan_block
product: coral
type: feature
status: review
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
    until: "2026-12-13T16:51-03:00"
blocked_by: "Dúvida para o dono: o on-us casa o BIN com card_products.bin por prefixo (como o SAIL-2 deixou) ou exato?"
reason: ""
evidence: [https://github.com/orla-bank/coral-cards/commit/c1dda19]
created: 2026-12-13
updated: "2026-12-13T12:51-03:00"
---

## Objetivo

Ajustar o `cards` ao contrato novo: ele só diz se o BIN é de um emissor do tenant.

## Critério de aceite

- [x] `card.classify` renomeado para `card.issuer.classify` no serviço
- [x] Montagem do `network_pan_block` removida do `cards`
- [x] `external_card_bins` removida
- [x] Testes do classify com tenant que tem e que não tem o BIN

## Contexto

- `services/coral-cards/SPEC.md` REQ-CRD-024 e 026
- `services/sail-acquiring/docs/adr/0021-emissor-pela-tabela-de-bins-e-coral-opcional.md`

## Handoffs

### 2026-12-13T12:51-03:00 · coral-2-onus · orchestrator
- Feito: `card.issuer.classify` agora casa o BIN com faixas de 8 dígitos por tenant (`card_product_bin_ranges`, V014, com RLS); a faixa mais estreita vence; BIN de 6 dígitos é guardado completado à direita. `external_card_bins` e o consumo de `rails.card.bin_table.received` saíram. O tenant vem do metadata `orla-tenant` (sem ele, `UNAUTHENTICATED`). SPEC REQ-CRD-024/026 e seção 6 atualizados. A montagem do `network_pan_block` já tinha saído no SAIL-2.
- Estado: commits 5a889c8 e c1dda19 no `main` do coral-cards. Passam o ClassifyCardTest, o ArchitectureTest, os 258 testes de unidade, o JooqCardProductRepositoryIT (Postgres real: dois tenants em paralelo, faixas sobrepostas, RLS com papel sem superusuário) e o CardsIT do classify por gRPC.
- Decisões: dono: faixas de 8 dígitos, a mais específica vence, sem prefixo em `card_products.bin`. Por conta própria: um BIN consultado com menos de 8 dígitos só é on-us se uma faixa o cobrir inteiro. Ainda não existe `orla-tenancy`, então há um `TenantServerInterceptor` local mínimo.
- Próximo passo: gravar as faixas ao criar o produto (`POST /v1/card-products` ou seed do ambiente), que hoje não existe; trocar o `TenantServerInterceptor` pelo `orla-tenancy` quando ele existir.
- Não fazer: não voltar a casar por prefixo de `card_products.bin`. O pom de todos os serviços ainda usa `orla-workflows`, que a plataforma dividiu: o build local só passa com a versão fixada sem commit.
