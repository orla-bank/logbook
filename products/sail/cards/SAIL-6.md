---
id: SAIL-6
title: "Código de erro do card-vault fora do ar no checkout"
product: sail
type: bug
status: ready
priority: p2
size: m
tags: []
repos: [sail-acquiring]
modules: [acquiring]
legacy: [acquiring]
epic: ""
depends_on: []
owner: l-furquim
blocked_by: ""
reason: ""
evidence: []
created: "2026-12-14"
updated: "2026-12-14T02:00-03:00"
---

## Objetivo

A chave do checkout e o selo devolvem `CARD_VAULT_UNAVAILABLE` quando o `card-vault` está fora, e não `CARDS_UNAVAILABLE`.

## Critério de aceite

- [ ] Código trocado nos dois caminhos
- [ ] Catálogo de erros e SPEC do `acquiring` alinhados
- [ ] Teste de cada caminho

## Contexto

- `services/sail-acquiring/SPEC.md`
- `docs/catalogs/errors-grpc-http.md`

## Handoffs
