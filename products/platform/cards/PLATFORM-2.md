---
id: PLATFORM-2
title: Dividir a orla-workflows em orla-workflows-client e orla-workflows-worker
product: platform
type: feature
status: review
priority: p0
size: m
tags: []
repos: [platform]
modules: []
legacy: []
epic: ""
depends_on: [OCEAN-3]
owner: l-furquim
claims:
  - by: orchestrator
    session: platform-2-workflows
    front: ""
    until: "2026-12-13T16:20-03:00"
blocked_by: ""
reason: ""
evidence: [https://github.com/orla-bank/platform/pull/1]
created: 2026-12-13
updated: "2026-12-13T12:20-03:00"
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

### 2026-12-13T12:20-03:00 · platform-2-workflows · orchestrator
- Feito: `orla-workflows` virou `orla-workflows-client` (pacote `com.orla.platform.workflows`: `WorkflowClient`, `ScheduleClient`, codec, MDC, `TaskQueue`/`TaskQueues`) e `orla-workflows-worker` (pacote `com.orla.platform.workflows.worker`: `TemporalWorkers`, `TemporalScheduleRegistrar`, `ScheduleSpec`, `WorkflowImplementations`, `@ActivityTaskQueue`). Um worker por task queue com registro (`<módulo>`, `-batch`, `-io`), filtrado por `orla.workflows.queues`. Worker Versioning ligado por padrão (`orla.workflows.versioning.*`, `PINNED`, `build-id` obrigatório). `orla-events` usa o worker como opcional e põe purge e replay no `-batch`. SPEC seção 5.6 atualizada.
- Estado: branch `feat/platform-2-workflows-split` no repo `platform`, PR https://github.com/orla-bank/platform/pull/1, aguardando review. Build do reactor inteiro verde.
- Decisões: interfaces renomeadas para `IScheduleRegistrar` e `IOrlaWorkers` (regra 10). `ScheduleSpec` e `WorkflowImplementations` ficam no `MAIN` sem queue explícito, para não haver schedule num queue sem worker. O template lê `ORLA_BUILD_ID` e desliga o versioning no perfil `local`. Perguntas abertas para o dono: (1) o replay de `parked_events` roda no worker, mas os handlers (`OrlaConsumers`) ficam no `-api` pela ADR 0033: replay vira sinal para o `-api`, ou o worker leva os consumidores? (2) com vários módulos numa distribution, um `TaskQueues` só não dá um queue por módulo (ADR 0016 do `platform`).
- Próximo passo: PLATFORM-3 usa `orla-workflows-client` no `-api` e `orla-workflows-worker` no `-worker`. O deploy (CI e chart) precisa passar `ORLA_BUILD_ID` ao worker, senão ele não sobe.
- Não fazer: não voltar a um artefato com propriedade de papel (recusado na ADR 0033); não pôr `ScheduleSpec` no client.
