---
id: KEEL-3
title: Perna de template do ledger com a conta vinda de params
product: keel
type: decision
status: review
priority: p2
size: s
tags: [money]
repos: [keel-ledger]
modules: [ledger]
legacy: []
epic: ""
depends_on: []
owner: l-furquim
claims:
  - by: orchestrator
    session: decisions-recorder
    front: ""
    until: "2026-12-13T16:44-03:00"
blocked_by: ""
reason: ""
evidence: [https://github.com/orla-bank/orla/commit/f67f9ae]
created: 2026-12-13
updated: "2026-12-13T12:45-03:00"
---

## Objetivo

Decidir se uma perna de template pode receber a conta em `params` e com que limites.

## Critério de aceite

- [x] Decisão tomada pelo dono do projeto
- [x] ADR registrada como Accepted, ou a Proposed atualizada
- [x] Cards que dependem dela ajustados

## Contexto

- `docs/architecture/06-ledger.md`
- `docs/OPEN-QUESTIONS.md`

## Handoffs

### 2026-12-13T12:44-03:00 · decisions-recorder · orchestrator
- Feito: decisão do dono (2026-12-13, critério: a opção mais madura, profissional, escalável e segura) registrada. Nova ADR 0042: perna de template com conta vinda de `params`; o ledger confere mesma LegalEntity, tipo da lista fechada da perna e conta `ACTIVE`. `06-ledger.md` e REQ-LED-033 no `keel-ledger` (ab0819b).
- Estado: docs atualizados e enviados à `main`; evidência: https://github.com/orla-bank/orla/commit/f67f9ae
- Decisões: as do dono, sem reabrir.
- Próximo passo: nenhum neste card; os cards de implementação seguem o que está nas ADRs e SPECs.
- Não fazer: não reabrir a decisão.
