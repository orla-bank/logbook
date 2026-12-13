---
id: CONNECT-2
title: Contrato de parceiro e postura e orçamento de tempo por binding
product: connect
type: feature
status: blocked
priority: p1
size: m
tags: [contract]
repos: [connect-runtime, apis]
modules: [connect]
legacy: []
epic: ""
depends_on: [CONNECT-3]
owner: l-furquim
blocked_by: "Dúvida para o dono: não há código nem protos do Connect (connect-runtime vazio). Falta um card antes para criar o runtime do Connect: abro esse card?"
reason: ""
evidence: []
created: 2026-12-13
updated: "2026-12-13T19:00-03:00"
---

## Objetivo

Publicar o contrato que o parceiro implementa e aplicar postura OPEN ou CLOSED e orçamento de tempo em cada binding.

## Critério de aceite

- [ ] Contrato de parceiro publicado no `apis`
- [ ] Postura e orçamento de tempo guardados no binding
- [ ] Timeout do orçamento aplicado na chamada síncrona, com a postura decidindo o resultado
- [ ] Testes de binding OPEN e CLOSED com o parceiro fora do ar

## Contexto

- `docs/adr/0038-contrato-de-parceiro-publicado-pela-orla.md`
- `docs/adr/0039-postura-e-orcamento-de-tempo-por-binding.md`
- `services/connect-runtime/SPEC.md`

## Handoffs
