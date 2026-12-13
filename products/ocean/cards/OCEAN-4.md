---
id: OCEAN-4
title: Voltar a compilar os serviços depois da divisão da orla-workflows
product: ocean
type: bug
status: doing
priority: p0
size: m
tags: []
repos: [orla]
modules: []
legacy: []
epic: ""
depends_on: []
owner: l-furquim
claims:
  - by: orchestrator
    session: ocean-4-build-fix
    front: ""
    until: "2026-12-13T16:55-03:00"
blocked_by: ""
reason: ""
evidence: []
created: 2026-12-13
updated: "2026-12-13T12:55-03:00"
---

## Objetivo

Os serviços Java que dependem de `orla-workflows` voltam a compilar na `main`, usando `orla-workflows-client` e `orla-workflows-worker`, sem migrar o serviço para o split Maven.

## Critério de aceite

- [ ] Nenhum `pom.xml` de serviço referencia mais `orla-workflows`
- [ ] Cada serviço depende do client e do worker enquanto não tiver o split da ADR 0033, e os imports renomeados (`IScheduleRegistrar`, `IOrlaWorkers`) ajustados
- [ ] `./mvnw verify` passa na `main` de cada serviço Java, com falhas antigas não relacionadas listadas no handoff
- [ ] Nenhuma versão fixada à mão fora do BOM

## Contexto

- `docs/adr/0033-worker-do-temporal-em-deployment-proprio.md`
- `platform/SPEC.md` §5.6
- Quebra apontada pelo CHANNEL-2 e pelo CORAL-2

## Handoffs
