---
id: CHANNEL-2
title: Formato e carga do arquivo de BINs das bandeiras
product: channel
type: feature
status: blocked
priority: p1
size: m
tags: []
repos: [channel-network]
modules: [network]
legacy: []
epic: ""
depends_on: [SAIL-2]
owner: l-furquim
blocked_by: "Dúvida para o dono: quais bandeiras entram primeiro e onde está a especificação do arquivo de BINs de cada uma? Agente não tem o layout oficial"
reason: ""
evidence: []
created: 2026-12-13
updated: "2026-12-13T12:04-03:00"
---

## Objetivo

Receber das bandeiras o arquivo de BINs e entregá-lo pela capacidade `card.bin-table.pull`.

## Critério de aceite

- [ ] Formato do arquivo descrito no SPEC: faixa de BIN, emissor, tipo, produto e país
- [ ] Carga periódica por bandeira, idempotente pela versão do arquivo
- [ ] `card.bin-table.pull` respondendo pelo contrato do SAIL-2
- [ ] Teste com arquivo de exemplo de cada bandeira suportada

## Contexto

- `services/channel-network/SPEC.md`
- `services/sail-acquiring/docs/adr/0021-emissor-pela-tabela-de-bins-e-coral-opcional.md`

## Handoffs
