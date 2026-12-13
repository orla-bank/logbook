---
id: KEEL-2
title: "Piloto: keel-ledger no padrão único, sem hexagonal"
product: keel
type: migration
status: doing
priority: p1
size: l
tags: [migration, money, tenancy]
repos: [keel-ledger]
modules: [ledger]
legacy: [ledger]
epic: ""
depends_on: [PLATFORM-3]
owner: l-furquim
claims:
  - by: orchestrator
    session: keel-2-ledger-pilot
    front: F1
    until: "2026-12-13T17:34-03:00"
blocked_by: ""
reason: ""
evidence: []
created: 2026-12-13
updated: "2026-12-13T13:34-03:00"
---

## Objetivo

Migrar o ledger para o padrão de pacotes único e o split Maven, validando o padrão antes dos outros serviços.

## Critério de aceite

- [ ] Pacote `com.orla.keel.ledger` com as pastas da ADR 0027, sem `domain/`, `application/port/` nem `adapter/`
- [ ] Casos de uso como `I*UseCase` com `impl/`; invariantes do journal e do hold em métodos da `entity`
- [ ] Portas falsas em memória trocadas por testes com Testcontainers e testes de unidade da `entity`
- [ ] Cenário de dois tenants em paralelo sem vazamento passando
- [ ] Artefatos `keel-ledger-core`, `-api`, `-worker` e `-workflow-api`
- [ ] PR aberto no `keel-ledger`

## Contexto

- `docs/adr/0027-estilo-por-modulo-e-pastas.md`
- `docs/adr/0033-worker-do-temporal-em-deployment-proprio.md`
- `services/keel-ledger/SPEC.md`
- `docs/architecture/06-ledger.md`
- `AGENTS.md` regra 18

## Frentes

### F1 · Split Maven e pacote raiz
- arquivos: services/keel-ledger/pom.xml, services/keel-ledger/keel-ledger-api/pom.xml, services/keel-ledger/keel-ledger-worker/pom.xml, services/keel-ledger/keel-ledger-workflow-api/pom.xml, services/keel-ledger/keel-ledger-core/pom.xml
- depende de: —
- [ ] feito

### F2 · Invariantes na entity e repositório jOOQ
- arquivos: services/keel-ledger/keel-ledger-core/src/main/java/com/orla/keel/ledger/entity, services/keel-ledger/keel-ledger-core/src/main/java/com/orla/keel/ledger/repository
- depende de: F1
- [ ] feito

### F3 · Casos de uso com I*UseCase e impl
- arquivos: services/keel-ledger/keel-ledger-core/src/main/java/com/orla/keel/ledger/usecase
- depende de: F2
- [ ] feito

### F4 · API, consumidores e worker
- arquivos: services/keel-ledger/keel-ledger-api, services/keel-ledger/keel-ledger-worker
- depende de: F3
- [ ] feito

## Handoffs
