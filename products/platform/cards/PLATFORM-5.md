---
id: PLATFORM-5
title: "Conferir as dependências entre produtos ao habilitar um produto"
product: platform
type: feature
status: ready
priority: p1
size: m
tags: [contract, tenancy]
repos: [platform-organizations, apis]
modules: [organizations]
legacy: []
epic: ""
depends_on: [PLATFORM-8]
owner: l-furquim
blocked_by: ""
reason: ""
evidence: []
created: "2026-12-13"
updated: "2026-12-13T16:00-03:00"
---

## Objetivo

A `ProductSubscription` recusa habilitar um produto sem os obrigatórios e mantém o módulo compartilhado ligado.

## Critério de aceite

- [ ] REQ-ORG-020: habilitação recusada com `PRODUCT_DEPENDENCY_MISSING`
- [ ] REQ-ORG-021 conforme o PLATFORM-8 decidir
- [ ] REQ-ORG-022: `card-vault` fica ligado enquanto Sail ou Coral estiver habilitado
- [ ] Testes com dois tenants e combinações de produtos

## Contexto

- `services/platform-organizations/SPEC.md` REQ-ORG-020 a 022
- `docs/adr/0040-nomes-dos-produtos.md` (dependências)

## Handoffs
