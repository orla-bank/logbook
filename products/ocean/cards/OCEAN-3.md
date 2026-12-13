---
id: OCEAN-3
title: Commitar a reorganização das docs de 12 e 13/12 em cada repositório
product: ocean
type: chore
status: review
priority: p0
size: m
tags: [docs]
repos: [orla]
modules: []
legacy: []
epic: ""
depends_on: [OCEAN-2]
owner: l-furquim
claims:
  - by: orchestrator
    session: ocean-3-docs
    front: ""
    until: "2026-12-13T16:09-03:00"
blocked_by: ""
reason: ""
evidence: [https://github.com/orgs/orla-bank/repositories]
created: 2026-12-13
updated: "2026-12-13T12:09-03:00"
---

## Objetivo

Publicar nos repositórios as docs reorganizadas: pastas renomeadas, SPECs e ADRs divididos, padrão único de código e dependências entre produtos.

## Critério de aceite

- [x] Cada repositório com mudança de docs tem um commit pequeno, em inglês e no imperativo, e o push feito
- [x] As 13 pastas novas viram repositórios git com o `origin` no repositório novo
- [x] O `services/payments` fica só com o README de legado e as ADRs que ficaram nele
- [x] O link check das docs passa, com só o link permitido do template de SPEC

## Contexto

- `AGENTS.md` regra 19 (commits)
- `docs/adr/0030-um-repositorio-por-pasta.md`
- `docs/adr/0027-estilo-por-modulo-e-pastas.md`

## Handoffs

### 2026-12-13T12:09-03:00 · ocean-3-docs · orchestrator
- Feito: commit e push em `main` das docs reorganizadas em `orla` (4 commits locais que faltavam, com o `.gitignore`), `apis`, `platform`, `dev`, `e2e`, `edge`, `deploy`, `infra`, `sandbox-simulator` e nos 25 `services/*` existentes, um commit por repo. As 13 pastas novas viraram repos (`git init -b main`, origin em `orla-bank/<pasta>`, push).
- Estado: todo repo do main checkout está limpo. O `services/payments` ficou só com README, AGENTS e as ADRs 0001 e 0002 nas docs; o código Java dele continua versionado e fora do escopo do card. O link check passa, com só o link do template de SPEC. Os únicos erros são dentro de `.worktrees/` de outras sessões.
- Decisões: só arquivos `.md` foram staged (`git add -A -- '**/*.md'`). Nenhum repo tinha mudança não-`.md`. O `.worktrees/` não rastreado na raiz, em `apis` e em alguns serviços é de outras sessões e não foi tocado.
- Próximo passo: revisar os commits na org e mover o card para `done`.
- Não fazer: não commitar `.worktrees/`, que pertence às sessões de outros cards.
