---
id: PLATFORM-7
title: Temporal no Postgres via CloudNativePG e Kafka via Strimzi na célula
product: platform
type: chore
status: doing
priority: p1
size: m
tags: [infra]
repos: [infra, deploy]
modules: []
legacy: []
epic: ""
depends_on: []
owner: l-furquim
claims:
  - by: orchestrator
    session: platform-7-cell-infra
    front: ""
    until: "2026-12-13T16:12-03:00"
blocked_by: "Dúvida para o dono: Kafka da célula por Strimzi ou serviço gerenciado (a ADR 0037 deixa os dois)? E o card só escreve manifestos, sem aplicar nada na AWS?"
reason: ""
evidence: []
created: 2026-12-13
updated: "2026-12-13T12:12-03:00"
---

## Objetivo

Subir na célula o Temporal sobre Postgres e o Kafka pelo Strimzi.

## Critério de aceite

- [ ] Kafka da célula pelo operador Strimzi, sem dependência de serviço gerenciado de nuvem (a Orla é multi-cloud e roda onde o cliente quiser)
- [ ] No ambiente local, o mais simples: Redpanda em um container, como hoje
- [ ] Cluster CloudNativePG para o Temporal, com backup para armazenamento de objetos configurável por nuvem
- [ ] Temporal apontando para esse Postgres
- [ ] Só manifestos e valores no `deploy` e no `infra`; nada aplicado em conta de nuvem
- [ ] ADR 0037 atualizada: Strimzi na célula, Redpanda só no local

## Contexto

- Decisão do dono em 2026-12-13: Strimzi na célula por ser multi-cloud; local o mais simples possível
- `docs/adr/0034-temporal-da-celula-sobre-postgres.md`
- `docs/adr/0037-kafka-na-celula-por-strimzi-ou-gerenciado.md`

## Handoffs
