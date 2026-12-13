---
id: KEEL-7
title: "tenant_id e RLS no keel-ledger"
product: keel
type: migration
status: ready
priority: p0
size: m
tags: [tenancy, money, migration]
repos: [keel-ledger]
modules: [ledger]
legacy: [ledger]
epic: ""
depends_on: [KEEL-2]
owner: l-furquim
blocked_by: ""
reason: ""
evidence: []
created: "2026-12-14"
updated: "2026-12-14T02:30-03:00"
---

## Objetivo

Todas as tabelas do ledger passam a ter `tenant_id` e RLS, com o tenant vindo do contexto (`orla-tenancy`) e recusa sem tenant, sem mudar a regra dos journals e holds.

## Critério de aceite

- [ ] Toda tabela de negócio do ledger com `tenant_id` e RLS ligada, por migration
- [ ] Toda gravação e leitura recebe o tenant do contexto; sem tenant, a operação é recusada em toda camada
- [ ] Chaves de idempotência e unicidade passam a incluir o `tenant_id`
- [ ] Cenário de dois tenants em paralelo sem vazamento passando, com Testcontainers
- [ ] `./mvnw verify` verde

## Contexto

- `AGENTS.md` regras 5, 6 e 18
- `docs/adr/0002-tenancy-organization-environment-legalentity-ledger.md`
- `docs/adr/0003-contexto-do-tenant-em-toda-camada.md`
- `services/keel-ledger/SPEC.md` §19 (distância do código atual)
- `docs/architecture/06-ledger.md`

## Handoffs
