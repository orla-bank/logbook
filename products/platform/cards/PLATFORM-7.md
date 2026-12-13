---
id: PLATFORM-7
title: Temporal no Postgres via CloudNativePG e Kafka via Strimzi na célula
product: platform
type: chore
status: blocked
priority: p1
size: m
tags: [infra]
repos: [infra, deploy]
modules: []
legacy: []
epic: ""
depends_on: []
owner: l-furquim
blocked_by: "Dúvida para o dono: Kafka da célula por Strimzi ou serviço gerenciado (a ADR 0037 deixa os dois)? E o card só escreve manifestos, sem aplicar nada na AWS?"
reason: ""
evidence: []
created: 2026-12-13
updated: "2026-12-13T12:04-03:00"
---

## Objetivo

Subir na célula o Temporal sobre Postgres e o Kafka pelo Strimzi.

## Critério de aceite

- [ ] Cluster CloudNativePG para o Temporal com backup
- [ ] Temporal apontando para ele
- [ ] Kafka da célula pelo Strimzi, com Redpanda só no local
- [ ] Argo CD sincronizando os dois sem diferença

## Contexto

- `docs/adr/0034-temporal-da-celula-sobre-postgres.md`
- `docs/adr/0037-kafka-na-celula-por-strimzi-ou-gerenciado.md`

## Handoffs
