---
id: PLATFORM-8
title: Confirmar o REQ-ORG-021 e os códigos de erro das dependências entre produtos
product: platform
type: decision
status: review
priority: p1
size: s
tags: []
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
    until: "2026-12-13T16:43-03:00"
blocked_by: ""
reason: ""
evidence: [https://github.com/orla-bank/orla/commit/71f440b]
created: 2026-12-13
updated: "2026-12-13T12:43-03:00"
---

## Objetivo

Decidir se cancelar um produto de que outro depende é recusado e confirmar `PRODUCT_DEPENDENCY_MISSING` e `PRODUCT_REQUIRED_BY_OTHER`.

## Critério de aceite

- [x] Decisão tomada pelo dono do projeto
- [x] ADR registrada como Accepted, ou a Proposed atualizada
- [x] Cards que dependem dela ajustados

## Contexto

- `services/platform-organizations/SPEC.md` REQ-ORG-021
- `docs/catalogs/errors-grpc-http.md`

## Handoffs

### 2026-12-13T12:43-03:00 · decisions-recorder · orchestrator
- Feito: decisão do dono (2026-12-13, critério: a opção mais madura, profissional, escalável e segura) registrada. REQ-ORG-021 mantido: cancelar produto exigido por outro habilitado é recusado com `PRODUCT_REQUIRED_BY_OTHER`; `PRODUCT_DEPENDENCY_MISSING` e `PRODUCT_REQUIRED_BY_OTHER` entraram em `docs/catalogs/errors-grpc-http.md`.
- Estado: docs atualizados e enviados à `main`; evidência: https://github.com/orla-bank/orla/commit/71f440b
- Decisões: as do dono, sem reabrir.
- Próximo passo: nenhum neste card; os cards de implementação seguem o que está nas ADRs e SPECs.
- Não fazer: não reabrir a decisão.
