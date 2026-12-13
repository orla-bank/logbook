---
id: PLATFORM-3
title: Gerar o esqueleto de serviço no padrão único com orla new module
product: platform
type: feature
status: doing
priority: p0
size: m
tags: []
repos: [dev, platform]
modules: []
legacy: []
epic: ""
depends_on: [PLATFORM-2]
owner: l-furquim
claims:
  - by: orchestrator
    session: platform-3-generator
    front: ""
    until: "2026-12-13T16:37-03:00"
blocked_by: ""
reason: ""
evidence: []
created: 2026-12-13
updated: "2026-12-13T12:37-03:00"
---

## Objetivo

Ter um gerador que cria qualquer serviço Java já no padrão de pacotes único e no split Maven, para todas as migrações partirem dele.

## Critério de aceite

- [ ] `orla new module <produto>-<servico>` gera `-core`, `-workflow-api`, `-api` e `-worker`
- [ ] Pacote raiz `com.orla.<produto>.<servico>` com as pastas da ADR 0027
- [ ] Um caso de uso de exemplo com `I<Acao>UseCase`, `Command`, `Result` e `impl/`
- [ ] O serviço gerado compila, passa no `orla-format` e nas regras ARCH e LAYOUT do platform
- [ ] Teste com Testcontainers de exemplo rodando

## Contexto

- `docs/adr/0027-estilo-por-modulo-e-pastas.md`
- `docs/adr/0033-worker-do-temporal-em-deployment-proprio.md`
- `dev/docs/adr/0006-comandos-orla-up-e-orla-tenant-create.md`
- `platform/SPEC.md` §7–9

## Handoffs
