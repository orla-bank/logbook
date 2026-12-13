---
id: PLATFORM-11
title: Fuso horário do Environment
product: platform
type: decision
status: review
priority: p2
size: s
tags: [tenancy]
repos: [platform-organizations]
modules: [organizations]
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
evidence: [https://github.com/orla-bank/orla/commit/f9088be]
created: 2026-12-13
updated: "2026-12-13T12:45-03:00"
---

## Objetivo

Decidir se o Environment guarda um fuso e quem o usa (fechamento, cobrança periódica, relatórios).

## Critério de aceite

- [x] Decisão tomada pelo dono do projeto
- [x] ADR registrada como Accepted, ou a Proposed atualizada
- [x] Cards que dependem dela ajustados

## Contexto

- `docs/architecture/05-tenancy-and-legal-entities.md`
- `docs/OPEN-QUESTIONS.md`

## Handoffs

### 2026-12-13T12:45-03:00 · decisions-recorder · orchestrator
- Feito: decisão do dono (2026-12-13, critério: a opção mais madura, profissional, escalável e segura) registrada. Nova ADR 0041: `timezone` IANA obrigatório no Environment, padrão `America/Sao_Paulo`, para fechamentos, agendas, cobrança periódica e relatórios; ledger e timestamps em UTC. `05-tenancy` e REQ-ORG-023 no `organizations` (b67caf6).
- Estado: docs atualizados e enviados à `main`; evidência: https://github.com/orla-bank/orla/commit/f9088be
- Decisões: as do dono, sem reabrir.
- Próximo passo: nenhum neste card; os cards de implementação seguem o que está nas ADRs e SPECs.
- Não fazer: não reabrir a decisão.
