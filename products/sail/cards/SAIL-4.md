---
id: SAIL-4
title: Split de pagamento para marketplace
product: sail
type: decision
status: review
priority: p2
size: s
tags: [money]
repos: [sail-acquiring]
modules: [acquiring]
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
evidence: [https://github.com/orla-bank/sail-acquiring/commit/b449a86]
created: 2026-12-13
updated: "2026-12-13T12:45-03:00"
---

## Objetivo

Decidir a ADR Proposed do split de pagamento na adquirência.

## Critério de aceite

- [x] Decisão tomada pelo dono do projeto
- [x] ADR registrada como Accepted, ou a Proposed atualizada
- [x] Cards que dependem dela ajustados

## Contexto

- `services/sail-acquiring/docs/adr/0020-split-de-pagamento-para-marketplace.md`

## Handoffs

### 2026-12-13T12:45-03:00 · decisions-recorder · orchestrator
- Feito: decisão do dono (2026-12-13, critério: a opção mais madura, profissional, escalável e segura) registrada. ADR 0020 do `acquiring` Accepted; pontos abertos fechados pela opção mais segura: UR por recebedor, limite de subcredenciador como parâmetro regulatório, retenção de risco por recebedor, chargeback e MDR proporcionais.
- Estado: docs atualizados e enviados à `main`; evidência: https://github.com/orla-bank/sail-acquiring/commit/b449a86
- Decisões: as do dono, sem reabrir.
- Próximo passo: nenhum neste card; os cards de implementação seguem o que está nas ADRs e SPECs.
- Não fazer: não reabrir a decisão.
