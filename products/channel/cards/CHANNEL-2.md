---
id: CHANNEL-2
title: Formato e carga do arquivo de BINs das bandeiras
product: channel
type: feature
status: doing
priority: p1
size: m
tags: []
repos: [channel-network]
modules: [network]
legacy: []
epic: ""
depends_on: [SAIL-2]
owner: l-furquim
claims:
  - by: orchestrator
    session: channel-2-bin-file
    front: ""
    until: "2026-12-13T16:36-03:00"
blocked_by: "Dúvida para o dono: quais bandeiras entram primeiro e onde está a especificação do arquivo de BINs de cada uma? Agente não tem o layout oficial"
reason: ""
evidence: []
created: 2026-12-13
updated: "2026-12-13T12:36-03:00"
---

## Objetivo

Receber das bandeiras o arquivo de BINs e entregá-lo pela capacidade `card.bin-table.pull`.

## Critério de aceite

- [ ] Bandeiras principais do mercado: Visa, Mastercard, Elo, American Express e Hipercard
- [ ] Formato provisório próprio da Orla (faixa de BIN, emissor, tipo, produto e país), lido por uma implementação de leitor por bandeira escolhida por fábrica, para trocar pelo layout oficial sem mexer no resto
- [ ] O caráter provisório fica explícito no código pelo nome das classes e do formato (por exemplo `Provisional...`), sem comentário
- [ ] Carga periódica por bandeira, idempotente pela versão do arquivo
- [ ] `card.bin-table.pull` respondendo pelo contrato do SAIL-2
- [ ] Teste com arquivo de exemplo de cada bandeira no formato provisório

## Contexto

- Decisão do dono em 2026-12-13: sem layout oficial por enquanto; formato provisório fácil de trocar
- `services/channel-network/SPEC.md`
- `services/sail-acquiring/docs/adr/0021-emissor-pela-tabela-de-bins-e-coral-opcional.md`

## Handoffs
