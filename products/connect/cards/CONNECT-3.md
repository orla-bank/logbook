---
id: CONNECT-3
title: Criar o runtime do Orla Connect no connect-runtime
product: connect
type: feature
status: doing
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
    front: F1
    until: "2026-12-13T16:16-03:00"
blocked_by: ""
reason: ""
evidence: []
created: 2026-12-13
updated: "2026-12-13T12:16-03:00"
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
- [ ] feito

### F2 · Recursos, persistência e API
- arquivos: services/connect-runtime/cmd, services/connect-runtime/api, services/connect-runtime/internal/catalog, services/connect-runtime/db
- depende de: F1
- [ ] feito

### F3 · Execução declarativa e desfechos
- arquivos: services/connect-runtime/internal/runtime
- depende de: F2
- [ ] feito

### F4 · Egress seguro e circuit breaker
- arquivos: services/connect-runtime/internal/egress
- depende de: F2
- [ ] feito

## Handoffs
