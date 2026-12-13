---
id: CONNECT-3
title: Criar o runtime do Orla Connect no connect-runtime
product: connect
type: feature
status: review
priority: p1
size: l
tags: [contract, tenancy, security]
repos: [connect-runtime, apis]
modules: [connect]
legacy: []
epic: ""
depends_on: []
owner: l-furquim
claims:
  - by: orchestrator
    session: connect-3-runtime
    front: F4
    until: "2026-12-13T16:44-03:00"
blocked_by: ""
reason: ""
evidence: [https://github.com/orla-bank/connect-runtime/commit/ddf986e17fdd658352072b23069bfcdf597b6595]
created: 2026-12-13
updated: "2026-12-13T12:46-03:00"
---

## Objetivo

Ter o primeiro corte do runtime do Connect em Go: os seis recursos, a execução de um conector declarativo com desfechos e idempotência, e o `CapabilityResolver` resolvendo por binding.

## Critério de aceite

- [ ] Contratos do Connect no `apis` (`orla.connect.v1`) com os seis recursos e a execução
- [ ] Serviço Go no esqueleto `cmd/`, `internal/`, `api/` com a `orla-go`, persistência sqlc em Postgres com `tenant_id` e RLS
- [ ] Capability, Provider, Connector, Connection, Binding e Execution criados e lidos pela API, com binding por LegalEntity
- [ ] Execução de conector declarativo HTTP com os desfechos `SUCCEEDED`, `FAILED`, `PENDING` e `UNKNOWN`, sem reenvio no `UNKNOWN`, e `idempotency_key` exigida em `command`
- [ ] `allowedHosts` obrigatório, bloqueio de host privado e de metadados de nuvem, credencial só de escrita e mascarada na execução, circuit breaker por tenant e conexão
- [ ] Chamada sem `orla-tenant` recusada; teste de dois tenants em paralelo sem vazamento
- [ ] Teste de ponta a ponta contra o simulador com sucesso, recusa e timeout

## Contexto

- `services/connect-runtime/SPEC.md` (REQ-CON-001 a 022)
- `docs/adr/0009-orla-connect-capacidades-e-conectores.md`
- `docs/adr/0025-linguagem-por-papel.md`
- `platform/docs/adr/0020-orla-go-para-os-servicos-go.md`
- `docs/adr/0010-contratos-em-protobuf-no-apis.md`
- Fica para o CONNECT-2: contrato de parceiro, postura e orçamento de tempo

## Frentes

### F1 · Contratos no apis
- arquivos: apis/orla/connect
- depende de: —
- [x] feito

### F2 · Recursos, persistência e API
- arquivos: services/connect-runtime/cmd, services/connect-runtime/api, services/connect-runtime/internal/catalog, services/connect-runtime/db
- depende de: F1
- [x] feito

### F3 · Execução declarativa e desfechos
- arquivos: services/connect-runtime/internal/runtime
- depende de: F2
- [x] feito

### F4 · Egress seguro e circuit breaker
- arquivos: services/connect-runtime/internal/egress
- depende de: F2
- [x] feito

## Handoffs

### 2026-12-13T12:16-03:00 · connect-3-runtime · orchestrator · F1
- Feito: F1. `orla/capability/v1/capability.proto` (CapabilityKind, option `capability` 50003, Outcome, CapabilityResult, CapabilityError, conforme ADR 0015 do apis) e `orla/connect/v1/` (`resources.proto` com os seis recursos e a Operation declarativa; `connect_service.proto` com Invoke, GetExecution e ResolveExecution; `connect_admin_service.proto` com Put/Get/List de Capability, Provider e Connector e Create/Get/List de Connection, Binding e List de Execution). `buf.gen.go.yaml` gera Go com gRPC para capability e connect; `go.mod` ganhou o grpc.
- Estado: branch `feat/connect-3-contracts` no apis, commit 6413df7, push feito. `buf lint` e `buf breaking` limpos, `go build ./gen/go/...` ok. PR abre junto com o do connect-runtime.
- Decisões: só o gRPC interno; Capability, Provider e Connector entram pelo `cell-agent` (Put*). Prefixos de id `cxn_`, `bnd_`, `exe_`. Credencial só de escrita (`CredentialInput`), a Connection só diz `has_credential`. Conector declarativo como proto estruturado (request com templates CEL, outcome por CEL, output, resolve_unknown, correlate).
- Próximo passo: F2 no connect-runtime consumindo `github.com/orla-bank/apis/gen/go/orla/connect/v1`.
- Não fazer: não pôr `google.api.http` no pacote interno; não criar `tenant_id` em mensagem.
- Perguntas: (1) o pacote público `orla.public.connect.v1` (REST do SPEC seção 8) e o `scope` no `access` ficam para outro card? (2) callers de ConnectAdminService: só `cell-agent` por ora, falta definir quem fala pelo console. (3) catálogo de erros diz `CONNECTION_CIRCUIT_OPEN`, o SPEC diz `CIRCUIT_OPEN`; seguimos o catálogo.

### 2026-12-13T12:31-03:00 · connect-3-runtime · orchestrator · F2
- Feito: F2. Serviço Go `github.com/orla-bank/connect-runtime` com `cmd/connect`, `internal/{catalog,execution,server,tenancy,apperr,clock,config,store}`, `db/migrations` (goose embutido) e `db/queries` (sqlc). Toda tabela com `tenant_id`, RLS habilitada e forçada pela `orla.tenant`. API gRPC `ConnectAdminService` inteira e `ConnectService.GetExecution`; `Invoke` e `ResolveExecution` ficam para a F3. Credencial só de escrita, selada com AES-256-GCM (`CONNECT_CREDENTIAL_KEY`).
- Estado: branch `feat/connect-3-runtime` do connect-runtime, commits 17fa410..6230fb8, sem push. `go test -race ./...` verde contra Postgres real, com o teste de dois tenants em paralelo e a recusa sem `orla-tenant`. Testes com OrbStack pedem `DOCKER_HOST=unix:///Users/furqas/.orbstack/run/docker.sock`. `go.work` local (não versionado) aponta para o worktree do apis.
- Decisões: `internal/tenancy` local no lugar da `orla-go`, que ainda não existe. O Binding exige conector `PUBLISHED` do mesmo provedor da conexão. `*.dominio` casa um rótulo só.
- Próximo passo: F3 (`internal/runtime`) e F4 (`internal/egress`) pelas costuras da nota `connect-3-f2-seams.md` da pasta de notas da sessão.
- Não fazer: não versionar `go.work` nem pôr `replace` no `go.mod`.
- Perguntas: (1) backend real do segredo (Vault ou External Secrets) e rotação da chave; (2) códigos de erro novos fora do catálogo: `CONNECTOR_VERSION_IMMUTABLE`, `CONNECTOR_CAPABILITY_MISSING`, `CONNECTION_PROVIDER_MISMATCH`, `BINDING_ALREADY_EXISTS`, `EXECUTION_TRANSITION_NOT_ALLOWED`; (3) como o Go consome o `gen/go` do apis, que não é versionado; (4) papel do relay do outbox que lê além da RLS; (5) `posture` e `sync_budget_ms` ficam para o CONNECT-2.

### 2026-12-13T12:44-03:00 · connect-3-runtime · orchestrator · F4
- Feito: F3 e F4. F3 (`internal/runtime`, `internal/runtime/expr`): Invoke e ResolveExecution com conector declarativo HTTP, desfechos SUCCEEDED, FAILED, PENDING e UNKNOWN por CEL (cel-go, limite de custo 10.000, 50 ms, 2.048 caracteres), `idempotency_key` exigida em command, mesma chave nunca reenvia, `UNKNOWN` fecha só por `resolve_unknown`, entrada e saída mascaradas. F4 (`internal/egress`): `allowedHosts` obrigatório, bloqueio de host privado e de metadados de nuvem no dial, redirect revalidado (POST não segue), credencial aplicada só no egress e retirada em redirect para outro host, circuit breaker por (tenant, conexão). `internal/tenancy` virou `internal/interimtenancy` até a `orla-go` (PLATFORM-14). Teste de ponta a ponta em `e2e/` contra o simulador real (`POST /bureau/queries`): sucesso e recusa.
- Estado: branch `feat/connect-3-runtime`, commits a3db9bd, b4369cd, 2a26687 e ddf986e. `go test -race ./...` verde nos 8 pacotes; `go test -race -tags e2e ./e2e/...` verde. Push para `main` aguarda a aprovação do dono nesta sessão.
- Decisões: erro de egress antes do envio vira FAILED com o código; erro depois do envio (timeout, reset, redirect recusado) vira UNKNOWN. Template que não monta é FAILED sem tentativa. Condição CEL com erro conta como falsa. Metadados de nuvem bloqueados mesmo com `WithAllowPrivateNetworks` (só local).
- Próximo passo: timeout de ponta a ponta quando o card do `sandbox-simulator` der o cenário de espera; `go.work` local até o PLATFORM-15.
- Não fazer: não repetir POST sem idempotência; não reenviar em UNKNOWN.
- Perguntas: (1) execução que cai entre `Start` e `Finish` fica em SENDING sem quem a feche; (2) o `resolve_unknown` só vê a entrada mascarada; (3) redirect ainda segue em DELETE; (4) SPEC diz `CIRCUIT_OPEN`, o catálogo diz `CONNECTION_CIRCUIT_OPEN`.
