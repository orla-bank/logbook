---
id: PLATFORM-10
title: Aprovação PCI para dois domínios de chave no mesmo deploy do card-vault
product: platform
type: decision
status: review
priority: p1
size: s
tags: [security, regulatory]
repos: [platform-card-vault]
modules: [card-vault]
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
evidence: [https://github.com/orla-bank/orla/commit/4e316c0]
created: 2026-12-13
updated: "2026-12-13T12:43-03:00"
---

## Objetivo

Confirmar se o `card-vault` pode ter as chaves do adquirente e do emissor no mesmo deploy, separadas por domínio.

## Critério de aceite

- [x] Decisão tomada pelo dono do projeto
- [x] ADR registrada como Accepted, ou a Proposed atualizada
- [x] Cards que dependem dela ajustados

## Contexto

- `services/platform-card-vault/SPEC.md` REQ-HSM-019 e 020
- `services/sail-acquiring/docs/adr/0021-emissor-pela-tabela-de-bins-e-coral-opcional.md`

## Handoffs

### 2026-12-13T12:43-03:00 · decisions-recorder · orchestrator
- Feito: decisão do dono (2026-12-13, critério: a opção mais madura, profissional, escalável e segura) registrada. ADR 0040 e ADR 0006: `card-vault` com um código e duas instâncias por domínio de chave (credenciador e emissor), cada uma com partição de HSM, hierarquia de chaves, service account e NetworkPolicy próprias; REQ-HSM-021 no `card-vault` (cfcf871) e REQ-ORG-022 reescrito no `organizations` (b67caf6).
- Estado: docs atualizados e enviados à `main`; evidência: https://github.com/orla-bank/orla/commit/4e316c0
- Decisões: as do dono, sem reabrir.
- Próximo passo: nenhum neste card; os cards de implementação seguem o que está nas ADRs e SPECs.
- Não fazer: não reabrir a decisão.
