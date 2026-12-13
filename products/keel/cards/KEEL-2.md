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
    front: F2
    until: "2026-12-13T18:00-03:00"
blocked_by: ""
reason: ""
evidence: []
created: 2026-12-13
updated: "2026-12-13T14:00-03:00"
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
- [x] feito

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

### 2026-12-13T13:40-03:00 · keel-2-ledger-pilot · orchestrator · F1
- Feito: F1. Agregador `keel-ledger` com `keel-ledger-workflow-api`, `-core`, `-worker` e `-api`, raiz `com.orla.keel.ledger`. Commit `1031b36` em `feat/keel-2` (origin). `verify` verde: 105 unitários e 43 ITs, igual à base (107 menos as duas regras antigas abaixo).
- Estado: os pacotes internos ainda são os antigos (`application/`, `domain/`, `infrastructure/`); F2 a F4 os trocam. O push direto para `main` do keel-ledger foi barrado pelo classificador de permissão; está em `origin/feat/keel-2` esperando aprovação.
- Decisões: `LedgerApplication` saiu do código (ADR 0027 item 5) e virou `LedgerTestApplication` nos testes do core e da api. Os ITs gRPC ficaram no `-api`, que tem o `-worker` como dependência de teste (o `HoldInvariantIT` precisa do workflow registrado). Os testes de categoria que usam o `LedgerMessageMapper` foram para o `-api`. O `ArchitectureTest` do core roda as regras antigas sem ARCH-08 e LAYOUT-01 até F4. Redis entra no core por `spring-boot-starter-data-redis` direto. jOOQ gerado em `com.orla.keel.ledger.infrastructure.adapter.outbound.persistence.jooq` até F2.
- Próximo passo: F2. Mover `domain/model` para `entity/` (o `sealed` `AccountTarget` vira `IAccountTarget`; records com lógica como `LineRequest`, `CachedBalance`, `InternalCode`, `HotAccounts` e `BlockedFunds` viram classes), `domain/exception` para `exception/`, os `Jooq*Repository` e o `LedgerRecordMapper` para `repository/` (jOOQ em `repository.jooq`), e apagar as portas `application/port/outbound`.
- Não fazer: `orla run ledger` (`./mvnw spring-boot:run` na raiz) não funciona mais até existir a `-local-app` da distribution (ADR 0033 item 8); não reponha um `*Application` no serviço. Rode o Maven com JDK 25 e `DOCKER_HOST` do OrbStack.

### 2026-12-13T14:00-03:00 · keel-2-ledger-pilot · orchestrator · F2
- Feito: F2. `domain/model` virou `entity/{account,balance,closure,hold,journal}`, `LedgerError` foi para `exception/`, as portas de `application/port/outbound` saíram e os `Jooq*Repository` e o cache Redis viraram classes em `repository/` (`EntryAccountRepository`, `HoldRepository`, `JournalRepository`, `HoldInvariantRepository`, `BalanceCacheRepository`), com o jOOQ gerado em `repository.jooq`. Commit `bdbbc56` em `origin/feat/keel-2`. `verify` verde: 61 unitários e 86 ITs (base de 148 menos a ARCH-04 antiga).
- Estado: SQL, ordem de lock, `FOR UPDATE`/`SKIP LOCKED`, `ON CONFLICT`, idempotência e outbox sem mudança (conferido por diff das consultas). Casos de uso ainda em `application/usecase`, config em `infrastructure/config`, gRPC em `infrastructure/adapter/inbound/grpc`. `main` do keel-ledger ainda não recebeu F1 e F2: o push direto para `main` espera aprovação do dono.
- Decisões: `sealed AccountTarget` virou `IAccountTarget`, com `default` que lança nos dois `switch`. Records com comportamento viraram classes Lombok (`HotAccounts`, `InternalCode`, `CachedBalance`, `BlockedFunds`, `HoldDivergence`, `Entry`, `LineRequest`) e métodos com substantivo ganharam verbo. `InMemoryLedger` saiu: `PostJournalTest`, `HoldFlowTest`, `CheckAccountClosureTest` e `CheckHoldInvariantTest` viraram `*IT` no core (mesmos 43 casos) sobre `LedgerITSupport` (Postgres, Redis, `FixedClock`, `EventsRecorder` sobre o outbox real). O mapeamento record jOOQ → entity é o `LedgerRecordMapper` estático e package-private em `repository/`.
- Próximo passo: F3. Mover `application/usecase/<assunto>` para `usecase/<assunto>` com `Command`/`Query`/`Result` de `application/dto` ao lado, garantir um `execute` público por caso de uso (ARCH-05; o `RecordJournalUseCase` é chamado por dentro de outros) e config para `config/`.
- Não fazer: o critério "dois tenants em paralelo sem vazamento" não fecha neste card: o schema não tem `tenant_id` nem RLS (SPEC seção 19), e pô-los muda comportamento e segurança, fora de uma migração de estrutura; precisa de card próprio. `LedgerProperties` ainda é record com `hotAccounts()`, para F3.
