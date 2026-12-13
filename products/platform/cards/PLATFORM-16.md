---
id: PLATFORM-16
title: "Backend de segredos da célula: Vault ou External Secrets"
product: platform
type: decision
status: review
priority: p1
size: m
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
    until: "2026-12-13T16:46-03:00"
blocked_by: ""
reason: ""
evidence: [https://github.com/orla-bank/orla/commit/734be69]
created: 2026-12-13
updated: "2026-12-13T12:46-03:00"
---

## Objetivo

Decidir onde ficam as credenciais das conexões do Connect e os outros segredos na célula. Até lá o CONNECT-3 sela com AES-256-GCM.

## Critério de aceite

- [x] Decisão tomada pelo dono do projeto
- [x] ADR registrada

## Contexto

- `docs/adr/0024-dado-pessoal-e-segredo.md`
- `services/connect-runtime/SPEC.md` REQ-CON-010

## Handoffs

### 2026-12-13T12:46-03:00 · decisions-recorder · orchestrator
- Feito: decisão do dono (2026-12-13, critério: a opção mais madura, profissional, escalável e segura) registrada. ADR 0024: segredo da célula pelo External Secrets Operator, backend por nuvem (AWS Secrets Manager, GCP Secret Manager, Azure Key Vault, HashiCorp Vault na BYOC sem provedor); nada no repositório nem em ConfigMap sem selo. `infra` (568c961) e `deploy` (1c87ee7) ajustados.
- Estado: docs atualizados e enviados à `main`; evidência: https://github.com/orla-bank/orla/commit/734be69
- Decisões: as do dono, sem reabrir.
- Próximo passo: nenhum neste card; os cards de implementação seguem o que está nas ADRs e SPECs.
- Não fazer: não reabrir a decisão.
