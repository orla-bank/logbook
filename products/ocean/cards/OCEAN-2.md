---
id: OCEAN-2
title: Renomear e criar os repositórios no orla-bank no padrão produto-servico
product: ocean
type: chore
status: doing
priority: p0
size: s
tags: []
repos: [orla]
modules: []
legacy: []
epic: ""
depends_on: []
owner: orchestrator
claims:
  - by: orchestrator
    session: local_0cab43a0
    front: ""
    until: "2026-12-13T15:48-03:00"
blocked_by: ""
reason: ""
evidence: []
created: 2026-12-13
updated: "2026-12-13T11:48-03:00"
---

## Objetivo

Deixar cada serviço num repositório do `orla-bank` com o mesmo nome da pasta, `[produto]-[servico]`.

## Critério de aceite

- [ ] Os 20 repositórios do mapa renomeados no GitHub, com o redirecionamento do nome antigo funcionando
- [ ] Os 13 repositórios novos criados como privados e vazios
- [ ] O `origin` de cada clone renomeado aponta para o nome novo
- [ ] `gh repo list orla-bank` não mostra mais nenhum nome antigo do mapa, além de `payments`

## Contexto

- `docs/adr/0030-um-repositorio-por-pasta.md` (regra de nomes)
- `docs/adr/0040-nomes-dos-produtos.md`
- `logbook/products.yml` (repos de cada produto)

## Handoffs
