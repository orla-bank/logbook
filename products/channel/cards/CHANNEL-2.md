---
id: CHANNEL-2
title: Formato e carga do arquivo de BINs das bandeiras
product: channel
type: feature
status: review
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
    until: "2026-12-13T16:48-03:00"
blocked_by: "Dúvida para o dono: quais bandeiras entram primeiro e onde está a especificação do arquivo de BINs de cada uma? Agente não tem o layout oficial"
reason: ""
evidence: [https://github.com/orla-bank/channel-network/commit/dd7ebb3d56386ca50d81a31ebec9d2fe88b803b7]
created: 2026-12-13
updated: "2026-12-13T12:48-03:00"
---

## Objetivo

Receber das bandeiras o arquivo de BINs e entregá-lo pela capacidade `card.bin-table.pull`.

## Critério de aceite

- [x] Bandeiras principais do mercado: Visa, Mastercard, Elo, American Express e Hipercard
- [x] Formato provisório próprio da Orla (faixa de BIN, emissor, tipo, produto e país), lido por uma implementação de leitor por bandeira escolhida por fábrica, para trocar pelo layout oficial sem mexer no resto
- [x] O caráter provisório fica explícito no código pelo nome das classes e do formato (por exemplo `Provisional...`), sem comentário
- [x] Carga periódica por bandeira, idempotente pela versão do arquivo
- [x] `card.bin-table.pull` respondendo pelo contrato do SAIL-2
- [x] Teste com arquivo de exemplo de cada bandeira no formato provisório

## Contexto

- Decisão do dono em 2026-12-13: sem layout oficial por enquanto; formato provisório fácil de trocar
- `services/channel-network/SPEC.md`
- `services/sail-acquiring/docs/adr/0021-emissor-pela-tabela-de-bins-e-coral-opcional.md`

## Handoffs

### 2026-12-13T12:48-03:00 · channel-2-bin-file · orchestrator
- Feito: CHANNEL-2 entregue no `main` do channel-network (d509589, 9453aeb, dd7ebb3). Formato provisório `ORLA_BIN_PROVISIONAL` 1 (linhas H/D/T separadas por pipe, com faixa, emissor, tipo, produto e país), um `Provisional<Bandeira>BinFileReader` por bandeira (VISA, MASTERCARD, ELO, AMEX, HIPERCARD), escolhido pelo bean `ICardBinFileReaderFactory` em `CardConfiguration`. `FetchCardBinTableUseCase` lista por bandeira (`kind=BIN_TABLE&brand=`) para cada LegalEntity credenciadora e publica um `rails.card.bin_table.received` com `file_id` `BIN-<ispb>-<bandeira>-<versão>`. Idempotência por versão com o índice único parcial V023 em `network_files`. O formato está no SPEC, seção de arquivos da bandeira.
- Estado: `verify` completo verde em local (unitários + RailsIT com Postgres e Redpanda reais). Amostras em `src/test/resources/card/bin/`.
- Decisões: faixas de 8 dígitos; uma de 6 dígitos vira `xxxxxx00..xxxxxx99`. O layout antigo do `CardWireCodec.readBinTable` e o golden `bin_table.txt` foram removidos. Leitores em `infrastructure/adapter/outbound/network/bintable/`, porque o repositório ainda usa o layout antigo e não `integration/`. `legal_entity_id` do evento fica vazio: o repositório ainda não tem a projeção da LegalEntity (usa GroupEntity).
- Próximo passo: o simulador (`sandbox-simulator`) precisa servir um arquivo por bandeira nesse formato em `/card/files?kind=BIN_TABLE&brand=`. Sem isso, o ambiente local não gera BINs. No `apis`, `consumers.yaml` ainda lista `cards`, e não `acquiring`, como consumidor de `rails.card.bin_table.received`.
- Não fazer: buildar o `main` do channel-network sem conserto: o pom pede `orla-workflows`, que saiu do BOM depois do split da plataforma. Localmente usei um pom temporário que fixa a versão 0.1.0, fora do commit. O RailsIT local precisa de `~/.orla/keys/ca/ca.pem` ou de `ORLA_RAILS_NETWORKS_SPI_KEYDIRECTORY`.
