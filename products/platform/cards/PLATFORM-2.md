---
id: PLATFORM-2
title: "Dividir a orla-workflows em orla-workflows-client e orla-workflows-worker"
product: platform
type: feature
status: ready
priority: p0
size: m
tags: []
repos: [platform]
modules: []
legacy: []
epic: ""
depends_on: [OCEAN-3]
owner: l-furquim
blocked_by: ""
reason: ""
evidence: []
created: "2026-12-13"
updated: "2026-12-13T16:00-03:00"
---

## Objetivo

Separar o lado que inicia e sinaliza workflows do lado que roda workers, para o `-api` não carregar o worker.

## Critério de aceite

- [ ] `orla-workflows-client` publicado, sem dependência de worker
- [ ] `orla-workflows-worker` publicado, com o registro de schedules só nele
- [ ] Task queues `<module>`, `<module>-batch` e `<module>-io` montadas pela lib
- [ ] Worker Versioning ligado no worker
- [ ] Testes no ambiente de teste do Temporal

## Contexto

- `docs/adr/0033-worker-do-temporal-em-deployment-proprio.md`
- `platform/SPEC.md` (libs)
- `docs/adr/0015-temporal-so-orquestra.md`

## Handoffs
