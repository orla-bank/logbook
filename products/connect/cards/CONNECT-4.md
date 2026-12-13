---
id: CONNECT-4
title: Corrigir as lacunas do primeiro corte do runtime do Connect
product: connect
type: bug
status: review
priority: p1
size: m
tags: [security]
repos: [connect-runtime]
modules: []
legacy: []
epic: ""
depends_on: []
owner: l-furquim
claims:
  - by: orchestrator
    session: connect-4-fixes
    front: ""
    until: "2026-12-13T18:04-03:00"
blocked_by: ""
reason: ""
evidence: [https://github.com/orla-bank/connect-runtime/commit/d808409]
created: 2026-12-13
updated: "2026-12-13T14:05-03:00"
---

## Objetivo

Fechar as falhas encontradas na entrega do CONNECT-3.

## Critério de aceite

- [ ] Execução que cai no meio da chamada não fica presa em `SENDING`: um reaper a leva para `UNKNOWN` e à consulta de estado
- [ ] A consulta de estado do `UNKNOWN` usa a entrada original guardada selada, não a mascarada
- [ ] Nenhum redirect é seguido em nenhum método (REQ-CON-009)
- [ ] Código do circuito aberto igual no SPEC e no catálogo de erros
- [ ] Testes de cada caso

## Contexto

- `services/connect-runtime/SPEC.md` REQ-CON-003, 009 e 011
- `docs/catalogs/errors-grpc-http.md`

## Handoffs

### 2026-12-13T14:04-03:00 · connect-4-fixes · orchestrator
- Feito: as quatro lacunas do CONNECT-3. (1) Egress nunca segue redirect, em nenhum método: a resposta 3xx volta ao conector como desfecho (`internal/egress`). (2) SPEC seção 13 passa a dizer `CONNECTION_CIRCUIT_OPEN`, igual ao catálogo e ao código. (3) A entrada original fica selada em `executions.sealed_input` (AES-256-GCM, chave derivada por HKDF da `CONNECT_CREDENTIAL_KEY` com o propósito `execution-input`, AAD = tenant + execução) e o `Resolve` usa ela, não a mascarada; é apagada ao chegar em `SUCCEEDED` ou `FAILED`. (4) Reaper (`internal/runtime/reaper.go`): execução em `SENDING` além de `connect.executions.sending_timeout` (padrão 60 s, mínimo 2x o timeout do egress) vai a `UNKNOWN` com o evento `connect.execution.unknown` e passa pela consulta de estado, sem reenvio. Testes unitários e com Postgres real (testcontainers), inclusive dois tenants, corrida entre resposta tardia e reaper, e e2e contra o simulador.
- Estado: connect-runtime `main`, commits 46e3c78 e d808409, com push. `go test -race -p 1 ./...` e `-tags e2e ./e2e/...` verdes.
- Decisões: não seguir redirect é mais estrito que "revalidar" e tira a credencial e o replay de cena. Leitura entre tenants do reaper por uma função `SECURITY DEFINER` (`connect_stale_sending`) cujo dono é o papel `connect_sweeper`, sem BYPASSRLS, com política que só vê linhas em `SENDING` e só devolve tenant e id; a mudança de estado roda na transação do tenant com `UPDATE ... WHERE state = 'SENDING' AND updated_at < cutoff`, então só uma réplica vence. Nada remoto dentro da transação: a consulta de estado vem depois. Resposta tardia de uma chamada já levada a `UNKNOWN` grava o estado permitido pela máquina ou devolve o atual, sem erro. Chave derivada por propósito para não dividir o orçamento de nonce do GCM com as credenciais.
- Próximo passo: ajustar a ADR 0009 e `docs/catalogs/security.md`, que ainda dizem "redirect é revalidado", para "redirect não é seguido" (a mudança no repo raiz não foi feita nesta sessão). Depois, o reaper pode virar um Schedule do Temporal quando o worker do connect existir (ADR 0015/0033).
- Não fazer: não usar a entrada mascarada para consulta de estado; não dar BYPASSRLS ao papel da aplicação para o reaper; não reenviar o comando de uma execução interrompida.
