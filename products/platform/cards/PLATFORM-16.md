---
id: PLATFORM-16
title: "Backend de segredos da célula: Vault ou External Secrets"
product: platform
type: decision
status: ready
priority: p1
size: m
tags: [needs-decision, security]
repos: [platform, deploy]
modules: []
legacy: []
epic: ""
depends_on: []
owner: l-furquim
blocked_by: ""
reason: ""
evidence: []
created: "2026-12-13"
updated: "2026-12-13T22:00-03:00"
---

## Objetivo

Decidir onde ficam as credenciais das conexões do Connect e os outros segredos na célula. Até lá o CONNECT-3 sela com AES-256-GCM.

## Critério de aceite

- [ ] Decisão tomada pelo dono do projeto
- [ ] ADR registrada

## Contexto

- `docs/adr/0024-dado-pessoal-e-segredo.md`
- `services/connect-runtime/SPEC.md` REQ-CON-010

## Handoffs
