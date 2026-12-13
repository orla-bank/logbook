---
id: PLATFORM-13
title: CVV do on-us sob a chave de zona on-us no card-vault
product: platform
type: decision
status: review
priority: p1
size: s
tags: [security]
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
    until: "2026-12-13T16:44-03:00"
blocked_by: ""
reason: ""
evidence: [https://github.com/orla-bank/sail-acquiring/commit/f3730b7]
created: 2026-12-13
updated: "2026-12-13T12:47-03:00"
---

## Objetivo

Decidir se o `card-vault` espera o CVV da venda on-us cifrado sob a chave de zona on-us do tenant, ou sob outra chave do domínio do emissor.

## Critério de aceite

- [x] Decisão tomada pelo dono do projeto
- [x] SPEC do `card-vault` e ADR 0021 do `acquiring` atualizados
- [x] SAIL-3 e CORAL-2 ajustados se a decisão mudar o contrato

## Contexto

- `services/platform-card-vault/SPEC.md` REQ-HSM-019 e 020
- `services/sail-acquiring/docs/adr/0021-emissor-pela-tabela-de-bins-e-coral-opcional.md`
- PR do contrato: https://github.com/orla-bank/apis/pull/1
- Relacionado: PLATFORM-10 (aprovação PCI dos dois domínios)

## Handoffs

### 2026-12-13T12:44-03:00 · decisions-recorder · orchestrator
- Feito: decisão do dono (2026-12-13, critério: a opção mais madura, profissional, escalável e segura) registrada. ADR 0021 do `acquiring`: no on-us, PIN e CVV sob a chave de zona on-us do tenant; o `card-vault` traduz zona → chave do emissor dentro do HSM (REQ-HSM-022, `platform-card-vault` cfcf871).
- Estado: docs atualizados e enviados à `main`; evidência: https://github.com/orla-bank/sail-acquiring/commit/f3730b7
- Decisões: as do dono, sem reabrir.
- Próximo passo: nenhum neste card; os cards de implementação seguem o que está nas ADRs e SPECs.
- Não fazer: não reabrir a decisão.
