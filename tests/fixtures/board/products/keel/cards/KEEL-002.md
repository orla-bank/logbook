---
id: KEEL-002
title: "Postar e estornar journals"
product: keel
type: feature
status: doing
priority: p1
size: l
tags: [money, contract]
repos: [keel-ledger, apis]
modules: [ledger]
legacy: []
epic: KEEL-001
depends_on: [KEEL-003]
owner: l-furquim
claims:
  - by: orchestrator
    session: local_ab12
    front: F1
    until: "2026-12-13T16:00:00-03:00"
blocked_by: ""
reason: ""
evidence: []
created: "2026-12-13T09:30:00-03:00"
updated: "2026-12-13T11:00:00-03:00"
---

## Objetivo

Postar e estornar journals com idempotência.

## Critério de aceite

- [ ] Journal postado.
- [ ] Journal estornado.

## Contexto

Depende do modelo de contas.

## Frentes

### F1 · Postar
- arquivos: src/main/post, src/test/post
- depende de: —
- [ ] feito

### F2 · Estornar
- arquivos: src/main/reverse
- depende de: F1
- [ ] feito

## Handoffs

### 2026-12-13T11:00:00-03:00 · local_ab12 · orchestrator · F1
- Feito: modelo do journal.
- Estado: testes de unidade passando.
- Decisões: chave de idempotência por movimento.
- Próximo passo: escrever o repositório.
- Não fazer: não criar saldo na tabela.
