---
id: CORAL-3
title: Produto de crédito configurável pelo tenant
product: coral
type: decision
status: review
priority: p2
size: s
tags: [money, regulatory]
repos: [coral-credit]
modules: [credit]
legacy: []
epic: ""
depends_on: []
owner: l-furquim
claims:
  - by: orchestrator
    session: decisions-recorder
    front: ""
    until: "2026-12-13T16:46-03:00"
blocked_by: ""
reason: ""
evidence: [https://github.com/orla-bank/coral-credit/commit/d812a88]
created: 2026-12-13
updated: "2026-12-13T12:46-03:00"
---

## Objetivo

Decidir a ADR Proposed do produto de crédito configurável.

## Critério de aceite

- [x] Decisão tomada pelo dono do projeto
- [x] ADR registrada como Accepted, ou a Proposed atualizada
- [x] Cards que dependem dela ajustados

## Contexto

- `services/coral-credit/docs/adr/0021-produto-de-credito-configuravel-pelo-tenant.md`

## Handoffs

### 2026-12-13T12:46-03:00 · decisions-recorder · orchestrator
- Feito: decisão do dono (2026-12-13, critério: a opção mais madura, profissional, escalável e segura) registrada. ADR 0021 do `credit` Accepted; pontos abertos pela opção mais segura: `FLOATING` fora do primeiro corte, sem teto legal a publicação é recusada, só `PERSONAL_LOAN` e `DIRECT_CREDIT` publicáveis.
- Estado: docs atualizados e enviados à `main`; evidência: https://github.com/orla-bank/coral-credit/commit/d812a88
- Decisões: as do dono, sem reabrir.
- Próximo passo: nenhum neste card; os cards de implementação seguem o que está nas ADRs e SPECs.
- Não fazer: não reabrir a decisão.
