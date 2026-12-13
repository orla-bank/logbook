---
id: OCEAN-2
title: Renomear e criar os repositórios no orla-bank no padrão produto-servico
product: ocean
type: chore
status: review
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
    until: "2026-12-13T15:50-03:00"
blocked_by: ""
reason: ""
evidence: [https://github.com/orgs/orla-bank/repositories]
created: 2026-12-13
updated: "2026-12-13T11:50-03:00"
---

## Objetivo

Deixar cada serviço num repositório do `orla-bank` com o mesmo nome da pasta, `[produto]-[servico]`.

## Critério de aceite

- [x] Os 20 repositórios do mapa renomeados no GitHub, com o redirecionamento do nome antigo funcionando
- [x] Os 13 repositórios novos criados como privados e vazios
- [x] O `origin` de cada clone renomeado aponta para o nome novo
- [x] `gh repo list orla-bank` não mostra mais nenhum nome antigo do mapa, além de `payments`

## Contexto

- `docs/adr/0030-um-repositorio-por-pasta.md` (regra de nomes)
- `docs/adr/0040-nomes-dos-produtos.md`
- `logbook/products.yml` (repos de cada produto)

## Handoffs

### 2026-12-13T11:50-03:00 · local_0cab43a0 · orchestrator
- Feito: 20 repositórios renomeados com gh repo rename, 13 criados privados e vazios, origin dos clones apontando para os nomes novos
- Estado: sem PR; conferido com gh repo list orla-bank, só payments, mobile e sample ficam fora do padrão (legado e fora do mapa)
- Decisões: as 13 pastas novas não foram inicializadas com git nem enviadas, isso é o OCEAN-3
- Próximo passo: o dono aceita o card e o OCEAN-3 começa
- Não fazer: não criar repositório com um nome antigo, isso quebra o redirecionamento do GitHub
