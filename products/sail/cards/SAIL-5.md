---
id: SAIL-5
title: "tenant_id e RLS nas tabelas do sail-acquiring"
product: sail
type: migration
status: ready
priority: p1
size: m
tags: [tenancy, migration]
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

Todas as tabelas de negócio do `sail-acquiring` passam a ter `tenant_id` e RLS, com o tenant vindo da credencial, fail-closed.

## Critério de aceite

- [ ] Toda tabela de negócio com `tenant_id` e RLS ligada
- [ ] A tabela `card_bins` tratada como dado de referência das bandeiras conforme a ADR 0017, ou com `tenant_id` se a ADR não a cobrir
- [ ] Requisição, mensagem e atividade sem tenant recusadas
- [ ] Teste de dois tenants em paralelo sem vazamento
- [ ] `./mvnw verify` verde

## Contexto

- `AGENTS.md` regra 6
- `docs/adr/0002-tenancy-organization-environment-legalentity-ledger.md`
- `docs/adr/0003-contexto-do-tenant-em-toda-camada.md`
- `docs/adr/0017-grafo-sem-ciclo-e-dado-de-referencia.md`
- Lacuna apontada pelo SAIL-3

## Handoffs
