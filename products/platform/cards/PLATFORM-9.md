---
id: PLATFORM-9
title: Identidade do chamador por RPC no Istio ambient
product: platform
type: decision
status: review
priority: p1
size: s
tags: [security]
repos: [platform, deploy]
modules: []
legacy: []
epic: ""
depends_on: []
owner: l-furquim
claims:
  - by: orchestrator
    session: decisions-recorder
    front: ""
    until: "2026-12-13T16:43-03:00"
blocked_by: ""
reason: ""
evidence: [https://github.com/orla-bank/orla/commit/9efd0d7]
created: 2026-12-13
updated: "2026-12-13T12:43-03:00"
---

## Objetivo

Decidir se a autorização por RPC usa waypoint ou só a identidade do par de serviços. Bloqueia a saída do Linkerd.

## Critério de aceite

- [x] Decisão tomada pelo dono do projeto
- [x] ADR registrada como Accepted, ou a Proposed atualizada
- [x] Cards que dependem dela ajustados

## Contexto

- `docs/adr/0036-istio-ambient-no-lugar-do-linkerd.md`
- `docs/catalogs/callers.md`
- `docs/catalogs/security.md`

## Handoffs

### 2026-12-13T12:43-03:00 · decisions-recorder · orchestrator
- Feito: decisão do dono (2026-12-13, critério: a opção mais madura, profissional, escalável e segura) registrada. ADR 0036: waypoint por namespace e `AuthorizationPolicy` L7 por método de gRPC; `callers.md`, `security.md`, `07-platform.md` e `infra/SPEC.md` ajustados; questão movida para Respondidas.
- Estado: docs atualizados e enviados à `main`; evidência: https://github.com/orla-bank/orla/commit/9efd0d7
- Decisões: as do dono, sem reabrir.
- Próximo passo: nenhum neste card; os cards de implementação seguem o que está nas ADRs e SPECs.
- Não fazer: não reabrir a decisão.
