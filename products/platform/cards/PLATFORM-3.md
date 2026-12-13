---
id: PLATFORM-3
title: Gerar o esqueleto de serviço no padrão único com orla new module
product: platform
type: feature
status: review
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
    until: "2026-12-13T16:51-03:00"
blocked_by: ""
reason: ""
evidence: [https://github.com/orla-bank/dev/commit/eb146fb]
created: 2026-12-13
updated: "2026-12-13T12:51-03:00"
---

## Objetivo

Ter um gerador que cria qualquer serviço Java já no padrão de pacotes único e no split Maven, para todas as migrações partirem dele.

## Critério de aceite

- [x] `orla new module <produto>-<servico>` gera `-core`, `-workflow-api`, `-api` e `-worker`
- [x] Pacote raiz `com.orla.<produto>.<servico>` com as pastas da ADR 0027
- [x] Um caso de uso de exemplo com `I<Acao>UseCase`, `Command`, `Result` e `impl/`
- [x] O serviço gerado compila, passa no `orla-format` e nas regras ARCH e LAYOUT do platform
- [x] Teste com Testcontainers de exemplo rodando

## Contexto

- `docs/adr/0027-estilo-por-modulo-e-pastas.md`
- `docs/adr/0033-worker-do-temporal-em-deployment-proprio.md`
- `dev/docs/adr/0006-comandos-orla-up-e-orla-tenant-create.md`
- `platform/SPEC.md` §7–9

## Handoffs

### 2026-12-13T12:51-03:00 · platform-3-generator · orchestrator
- Feito: `orla new module <produto>-<servico>` no `dev` ([eb146fb](https://github.com/orla-bank/dev/commit/eb146fb)), gerando de `platform/template` os artefatos `-core`, `-workflow-api`, `-api` e `-worker` no pacote `com.orla.<produto>.<servico>`, com o caso de uso `example` (`I*UseCase`, `Command`, `Result`, `impl/`) e formatação pelo `orla-format:apply` no fim. No `platform` ([3b4cc3a](https://github.com/orla-bank/platform/commit/3b4cc3a)): template novo, regras da seção 9 em `OrlaServiceArchitectureRules` e `OrlaServiceLayoutRules` com teste, e Spring Modulith 2.1.3 no `orla-bom`. O `sandbox-example` gerado passou no `./mvnw verify`: compila, gera o jOOQ, passa no `orla-format:check`, nas 23 regras ARCH e LAYOUT dos três módulos, no IT com Testcontainers (dois tenants e escrita sem tenant) e no teste do workflow. A amostra não foi commitada.
- Estado: tudo está no `main` do `dev` e do `platform`, sem PR. Os critérios do card estão cumpridos.
- Decisões: as regras antigas (`OrlaArchitectureRules` e `OrlaLayoutRules`) ficam, porque 20 serviços as importam, e o template antigo foi para `platform/template-legacy`, só para o `orla new service`. Os dois saem com a última migração ([ADR 0019 do platform](https://github.com/orla-bank/platform/blob/main/docs/adr/0019-templates-de-modulo-e-regras-de-arquitetura.md)). Os artefatos não têm `main` (`spring-boot.repackage.skip`), e o IT sobe uma aplicação de teste. As migrações ficam em `db/migration`, porque o plugin do jOOQ lê esse caminho. Sem o `orla-tenancy`, a tabela tem `tenant_id` com default `nullif(current_setting('orla.tenant', true), '')` e RLS forçado, e o teste abre o tenant com o papel de app, porque o usuário do Testcontainers é superusuário.
- Próximo passo: o KEEL-2 roda `orla new module keel-ledger`, que pega a porta do `services.yaml`, e move o código para os pacotes. A troca no `ArchitectureTest` é para `OrlaService*Rules`.
- Não fazer: não use `-o` no Maven antes de baixar o `spring-modulith-bom`. O Testcontainers só acha o OrbStack com `DOCKER_HOST=unix://$HOME/.orbstack/run/docker.sock` e `TESTCONTAINERS_DOCKER_SOCKET_OVERRIDE=/var/run/docker.sock`. O `hsm-v1` do `~/.m2` estava sem classes; foi reinstalado com `buf generate` no `apis`. O `TestPollMerchantCodesTimeoutSaysWhatIsMissing` do `dev` falha também no `origin/main`, sem relação com este card.
