---
id: KEEL-6
title: Dívida de tarifa sem saldo
product: keel
type: decision
status: review
priority: p2
size: s
tags: [money]
repos: [keel-pricing]
modules: [pricing]
legacy: []
epic: ""
depends_on: []
owner: l-furquim
claims:
  - by: orchestrator
    session: decisions-recorder
    front: ""
    until: "2026-12-13T16:45-03:00"
blocked_by: ""
reason: ""
evidence: [https://github.com/orla-bank/keel-pricing/commit/cb967c1]
created: 2026-12-13
updated: "2026-12-13T12:45-03:00"
---

## Objetivo

Decidir a ADR Proposed da dívida de tarifa quando a conta não tem saldo.

## Critério de aceite

- [x] Decisão tomada pelo dono do projeto
- [x] ADR registrada como Accepted, ou a Proposed atualizada
- [x] Cards que dependem dela ajustados

## Contexto

- `services/keel-pricing/docs/adr/0007-divida-de-tarifa-sem-saldo.md`

## Handoffs

### 2026-12-13T12:45-03:00 · decisions-recorder · orchestrator
- Feito: decisão do dono (2026-12-13, critério: a opção mais madura, profissional, escalável e segura) registrada. ADR 0007 do `pricing` Accepted; o ponto aberto (dívida no encerramento) ficou na opção mais segura: dívida aberta bloqueia o encerramento e não é baixada.
- Estado: docs atualizados e enviados à `main`; evidência: https://github.com/orla-bank/keel-pricing/commit/cb967c1
- Decisões: as do dono, sem reabrir.
- Próximo passo: nenhum neste card; os cards de implementação seguem o que está nas ADRs e SPECs.
- Não fazer: não reabrir a decisão.
