---
id: RUDDER-2
title: Como o compliance revela o documento sem o Orla Beacon
product: rudder
type: decision
status: review
priority: p2
size: s
tags: [regulatory]
repos: [rudder-compliance]
modules: [compliance]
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
evidence: [https://github.com/orla-bank/orla/commit/4e316c0]
created: 2026-12-13
updated: "2026-12-13T12:46-03:00"
---

## Objetivo

Decidir de onde o `compliance` tira o documento para o reporte regulatório e o COAF quando o tenant não tem o Beacon.

## Critério de aceite

- [x] Decisão tomada pelo dono do projeto
- [x] ADR registrada como Accepted, ou a Proposed atualizada
- [x] Cards que dependem dela ajustados

## Contexto

- `services/rudder-compliance/SPEC.md`
- `docs/adr/0040-nomes-dos-produtos.md` (Rudder → Beacon)
- `docs/OPEN-QUESTIONS.md`

## Handoffs

### 2026-12-13T12:44-03:00 · decisions-recorder · orchestrator
- Feito: decisão do dono (2026-12-13, critério: a opção mais madura, profissional, escalável e segura) registrada. ADR 0040 sem ressalva em Rudder → Beacon; `compliance` guarda cópia própria do documento, selada pela `orla-crypto`, só revelada para reporte regulatório e COAF (REQ-CMP-019, `rudder-compliance` edfc97a); `RevealDocument` sem o `compliance` no `parties` (a533669) e em `callers.md`.
- Estado: docs atualizados e enviados à `main`; evidência: https://github.com/orla-bank/orla/commit/4e316c0
- Decisões: as do dono, sem reabrir.
- Próximo passo: nenhum neste card; os cards de implementação seguem o que está nas ADRs e SPECs.
- Não fazer: não reabrir a decisão.
