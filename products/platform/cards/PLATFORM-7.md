---
id: PLATFORM-7
title: Temporal no Postgres via CloudNativePG e Kafka via Strimzi na célula
product: platform
type: chore
status: review
priority: p1
size: m
tags: [infra]
repos: [infra, deploy]
modules: []
legacy: []
epic: ""
depends_on: []
owner: l-furquim
claims:
  - by: orchestrator
    session: platform-7-cell-infra
    front: ""
    until: "2026-12-13T16:22-03:00"
blocked_by: "Dúvida para o dono: Kafka da célula por Strimzi ou serviço gerenciado (a ADR 0037 deixa os dois)? E o card só escreve manifestos, sem aplicar nada na AWS?"
reason: ""
evidence: [https://github.com/orla-bank/deploy/pull/1]
created: 2026-12-13
updated: "2026-12-13T12:22-03:00"
---

## Objetivo

Subir na célula o Temporal sobre Postgres e o Kafka pelo Strimzi.

## Critério de aceite

- [ ] Kafka da célula pelo operador Strimzi, sem dependência de serviço gerenciado de nuvem (a Orla é multi-cloud e roda onde o cliente quiser)
- [ ] No ambiente local, o mais simples: Redpanda em um container, como hoje
- [ ] Cluster CloudNativePG para o Temporal, com backup para armazenamento de objetos configurável por nuvem
- [ ] Temporal apontando para esse Postgres
- [ ] Só manifestos e valores no `deploy` e no `infra`; nada aplicado em conta de nuvem
- [ ] ADR 0037 atualizada: Strimzi na célula, Redpanda só no local

## Contexto

- Decisão do dono em 2026-12-13: Strimzi na célula por ser multi-cloud; local o mais simples possível
- `docs/adr/0034-temporal-da-celula-sobre-postgres.md`
- `docs/adr/0037-kafka-na-celula-por-strimzi-ou-gerenciado.md`

## Handoffs

### 2026-12-13T12:19-03:00 · platform-7-cell-infra · orchestrator
- Feito: PRs ligados orla-bank/deploy#1 (chart `orla-cell`, células `staging` e `prod`, `apps/`), orla-bank/infra#1 (docs só Strimzi) e orla-bank/orla#1 (ADR 0037). Nada aplicado.
- Estado: em review. `helm template` e `kubeconform` não rodaram: não há os binários e o dono não aprovou baixar as imagens. Houve `kubectl kustomize` dos apps, renderização aproximada com `text/template` do Go e leitura dos templates do chart do Temporal (antes da pergunta, cópias de alguns deles e do values.yaml foram salvas no diretório temporário da sessão). Os checkouts `deploy/` e `infra/` ficaram nas branches `platform-7-*`; o PR da ADR usa o worktree `.worktrees/platform-7-adr-0037`.
- Decisões: Strimzi sem opção gerenciada (dono, 13/12); `deploy` não tinha manifestos, então segue a estrutura planejada no README e nas ADRs 0001 e 0002; backup pelo plugin Barman Cloud, com o `spec.configuration` por célula; `numHistoryShards: 512` (não muda depois do primeiro deploy).
- Próximo passo: com `helm` disponível, rodar `helm template` e `kubeconform` no `charts/orla-cell` e no chart do Temporal com os values das duas células.
- Não fazer: não aplicar em cluster ou nuvem. Ficaram de fora Apicurio, autenticação no Kafka, criação de tópicos, alertas, buckets e identidades no `infra`, e as citações a Kafka gerenciado em `docs/adr/README.md`, ADR 0019 e 07-platform.

### 2026-12-13T12:22-03:00 · platform-7-cell-infra · orchestrator
- Feito: orla-bank/orla#1 agora também alinha o índice das ADRs, a ADR 0019, o 07-platform e o glossário ao Strimzi na célula.
- Estado: em review, com deploy#1, infra#1 e orla#1. Links relativos conferidos com um script próprio (a raiz não tem um): 3 quebrados já existentes, em `00-overview.md`, `02-domains.md` e `SPEC.template.md`.
- Decisões: o nome do arquivo da ADR 0037 não mudou, para não quebrar links.
- Próximo passo: review dos três PRs; `helm template` e `kubeconform` seguem sem rodar (ver o handoff anterior).
- Não fazer: não tratar as citações a MSK Connect como Kafka gerenciado pendente; são histórico do Debezium.
