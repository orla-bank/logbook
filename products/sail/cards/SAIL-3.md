---
id: SAIL-3
title: Classificar o emissor pela tabela card_bins no sail-acquiring
product: sail
type: feature
status: review
priority: p1
size: m
tags: [security]
repos: [sail-acquiring]
modules: [acquiring]
legacy: [acquiring]
epic: ""
depends_on: [SAIL-2, CHANNEL-2]
owner: l-furquim
claims:
  - by: orchestrator
    session: sail-3-bin-table
    front: ""
    until: "2026-12-13T17:55-03:00"
blocked_by: ""
reason: ""
evidence: [https://github.com/orla-bank/sail-acquiring/commit/cb82f9abb262dd89137616252fbfbc1b0f7a1e05]
created: 2026-12-13
updated: "2026-12-13T13:55-03:00"
---

## Objetivo

O `acquiring` identifica o emissor sozinho e só pergunta ao Coral para decidir o on-us.

## Critério de aceite

- [ ] Tabela `card_bins` carregada por `card.bin-table.pull`
- [ ] `card.issuer.classify` chamado só com o Coral habilitado e só para o on-us
- [ ] Com o `cards` ausente ou fora do ar antes do roteamento, a venda vai pela bandeira
- [ ] `network_pan_block` do off-us montado pelo `TranslateToZone`
- [ ] Testes do roteamento on-us e off-us

## Contexto

- `services/sail-acquiring/docs/adr/0021-emissor-pela-tabela-de-bins-e-coral-opcional.md`
- `services/sail-acquiring/SPEC.md` REQ-ACQ-034 e 035

## Handoffs

### 2026-12-13T13:55-03:00 · sail-3-bin-table · orchestrator
- Feito: o `sail-acquiring` classifica o emissor pela `card_bins` (V020), carregada pelo evento `rails.card.bin_table.received` (`BinTableEventsConsumer` → `ReceiveBinTableUseCase`). `ClassifyCardUseCase` lê o BIN no `card-vault` (`ClassifyPan`/`ClassifySealedCard`), acha a faixa mais estreita, pergunta `card.issuer.classify` só com `orla.acquiring.on-us.enabled` e só com o BIN, e monta os blocos com `TranslateToZone` (bandeira ou on-us). On-us manda `network_pan_block`, `pin_block` e `cvv_data` traduzidos. 61 ITs reabilitados e 3 novos; `verify` verde (538 unitários e 85 ITs).
- Estado: no `main` do `sail-acquiring`, commits 4b725bd, 2378fac e cb82f9a.
- Decisões: (1) o Coral habilitado é a propriedade `orla.acquiring.on-us.enabled`, padrão `false`, que é a configuração da célula pela `ProductSubscription` (ADR 0002); a plataforma ainda não expõe os módulos do tenant. (2) O classify roda com `OrlaCalls.withoutRetry`, com o prazo de 300 ms e o circuit breaker do canal `cards`; qualquer falha, ou o `cards` sem endereço, vira off-us. (3) A `card_bins` segue o repo, sem `tenant_id` e sem RLS, porque nenhuma tabela do serviço tem; a busca não filtra a LegalEntity, porque o lojista ainda não tem uma. (4) Um arquivo mais antigo que a tabela da bandeira é ignorado, com um advisory lock por bandeira; a linha que não é faixa é descartada; o `card-vault` fora responde `91`.
- Próximo passo: com a migração de tenancy do repo, pôr `tenant_id`, RLS e o filtro por `legal_entity_id` na `card_bins`. `GetCardEncryptionKey` e `SealCheckoutCard` ainda respondem `CARDS_UNAVAILABLE` em vez de `CARD_VAULT_UNAVAILABLE` (item 8 da ADR 0021, fora deste card).
- Não fazer: voltar a recusar a venda com `91` quando o `cards` cai antes do roteamento, nem mandar o bloco do cartão ao `cards`.
