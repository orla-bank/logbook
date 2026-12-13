---
id: PLATFORM-6
title: "Relay do outbox com Debezium embutido e fallback por polling"
product: platform
type: feature
status: ready
priority: p1
size: m
tags: []
repos: [platform, deploy]
modules: []
legacy: []
epic: ""
depends_on: [PLATFORM-3]
owner: l-furquim
blocked_by: ""
reason: ""
evidence: []
created: "2026-12-13"
updated: "2026-12-13T16:00-03:00"
---

## Objetivo

Publicar o outbox sem Kafka Connect, num pod de relay com Debezium embutido.

## Critério de aceite

- [ ] Relay lendo o outbox de cada serviço e publicando com as extensões de tenant
- [ ] Fallback por polling quando o slot de replicação cai
- [ ] Sem evento perdido nem fora de ordem por agregado no teste de queda
- [ ] Manifesto do relay no `deploy`

## Contexto

- `docs/adr/0035-outbox-por-debezium-embutido-sem-kafka-connect.md`
- `docs/adr/0014-outbox-e-inbox.md`
- `docs/adr/0013-eventos-cloudevents-com-tenant.md`

## Handoffs
