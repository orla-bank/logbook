---
id: GAUGE-2
title: Score externo no orçamento do cartão e postura padrão de fraud.assess e limits.check
product: gauge
type: decision
status: review
priority: p1
size: s
tags: [security]
repos: [gauge-rules]
modules: [rules]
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
evidence: [https://github.com/orla-bank/gauge-rules/commit/3a92f23]
created: 2026-12-13
updated: "2026-12-13T12:44-03:00"
---

## Objetivo

Decidir como o score externo `fraud.score@1` cabe no orçamento de 80 ms da autorização de cartão e se a postura padrão é OPEN ou CLOSED.

## Critério de aceite

- [x] Decisão tomada pelo dono do projeto
- [x] ADR registrada como Accepted, ou a Proposed atualizada
- [x] Cards que dependem dela ajustados

## Contexto

- `services/gauge-rules/docs/adr/0014-motor-de-fraude-personalizavel-pelo-tenant.md`
- `docs/adr/0039-postura-e-orcamento-de-tempo-por-binding.md`

## Handoffs

### 2026-12-13T12:44-03:00 · decisions-recorder · orchestrator
- Feito: decisão do dono (2026-12-13, critério: a opção mais madura, profissional, escalável e segura) registrada. ADR 0014 do `rules` e REQ-FRD-039: `fraud.score@1` com até 40 ms por Binding dentro dos 80 ms; no timeout valem as regras internas em stand-in, nunca aprovação automática. ADR 0039 item 14 (orla f67f9ae): `limits.check` e `fraud.assess` em `CLOSED` por padrão; `fraud-and-aml.md` ajustado.
- Estado: docs atualizados e enviados à `main`; evidência: https://github.com/orla-bank/gauge-rules/commit/3a92f23
- Decisões: as do dono, sem reabrir.
- Próximo passo: nenhum neste card; os cards de implementação seguem o que está nas ADRs e SPECs.
- Não fazer: não reabrir a decisão.
