---
id: PLATFORM-4
title: Dar uma porta própria a cada serviço dividido no dev/services.yaml
product: platform
type: chore
status: review
priority: p0
size: s
tags: []
repos: [dev, orla]
modules: []
legacy: []
epic: ""
depends_on: [OCEAN-3]
owner: l-furquim
claims:
  - by: orchestrator
    session: platform-4-ports
    front: ""
    until: "2026-12-13T16:25-03:00"
blocked_by: ""
reason: ""
evidence: [https://github.com/orla-bank/dev/commit/cd7625072fb17d735839f11ad911bd77e1e2cd9c, https://github.com/orla-bank/dev/pull/1]
created: 2026-12-13
updated: "2026-12-13T12:25-03:00"
---

## Objetivo

Acabar com as portas compartilhadas herdadas dos repositórios que guardavam mais de um serviço.

## Critério de aceite

- [ ] Cada serviço de `services/` tem porta própria no `dev/services.yaml`
- [ ] A tabela de portas do `07-platform` bate com o `services.yaml`
- [ ] Os SPECs dos serviços divididos citam a porta nova

## Contexto

- `docs/architecture/07-platform.md` (tabela de portas)
- `dev/SPEC.md`

## Handoffs

### 2026-12-13T12:16-03:00 · platform-4-ports · orchestrator
- Feito: cada serviço de `services/` tem porta própria no `dev/services.yaml`; tabelas do `07-platform` e do `dev/SPEC.md` e os SPECs/READMEs dos divididos atualizados.
- Estado: em `main`, com push. dev cd76250, orla ca8e615 e um commit em cada um dos 9 serviços com SPEC alterado.
- Decisões: nenhuma porta que já era única mudou. Novas: events-hub 9101, customer-auth 9103, gateway-authz 9104, ted 9105, transfers 9106, pricing 9107, reconciliation 9108, receivables 9109, connect-runtime 9110 (a 9100 é do card-vault), organizations 9111, catalog 9112, saas-billing 9113, console-web 9114. Entradas antigas ganharam `dir:`; as sem código só reservam porta, fora de compose e bundles.
- Próximo passo: revisar. Onde o código ainda está no repositório antigo, o serviço responde pela porta de lá até o código mudar.
- Não fazer: não apontar `ext_authz` para a 9104 antes de o código sair do `platform-iam`. O teste `TestPollMerchantCodesTimeoutSaysWhatIsMissing` do `dev/cli` falha pelo timeout de 20ms e não lê o `services.yaml`.

### 2026-12-13T12:21-03:00 · platform-4-ports · orchestrator
- Feito: o dono pediu PRs no lugar do push direto. O commit foi revertido no `main` dos 11 repos e a mesma mudança está na branch `chore/platform-4-ports`, com um PR por repo.
- Estado: 11 PRs abertos, ligados entre si. PR principal: https://github.com/orla-bank/dev/pull/1. O `main` está como antes do card.
- Decisões: entrega por branch e PR; sem force-push, os reverts ficam no histórico.
- Próximo passo: revisar e fazer merge dos 11 PRs.
- Não fazer: não tratar os commits cd76250, ca8e615 e irmãos como entregues (foram revertidos). O teste `TestPollMerchantCodesTimeoutSaysWhatIsMissing` falha pelo timeout de 20ms, sem relação com as portas; não corrigir neste card.

### 2026-12-13T12:25-03:00 · platform-4-ports · orchestrator
- Feito: o dono pediu o merge; os 11 PRs de `chore/platform-4-ports` foram mergeados (rebase).
- Estado: a mudança está no `main` dos 11 repos. Card em review, esperando ser aceito.
- Decisões: nada novo.
- Próximo passo: mover o card para done.
- Não fazer: não corrigir aqui o teste `TestPollMerchantCodesTimeoutSaysWhatIsMissing` (timeout de 20ms no `dev/cli`, sem relação com as portas).
