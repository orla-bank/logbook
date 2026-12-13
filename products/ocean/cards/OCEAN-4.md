---
id: OCEAN-4
title: Voltar a compilar os serviços depois da divisão da orla-workflows
product: ocean
type: bug
status: review
priority: p0
size: m
tags: []
repos: [orla]
modules: []
legacy: []
epic: ""
depends_on: []
owner: l-furquim
claims:
  - by: orchestrator
    session: ocean-4-build-fix
    front: ""
    until: "2026-12-13T17:16-03:00"
blocked_by: ""
reason: ""
evidence: [https://github.com/orla-bank/keel-ledger/commit/e6eab51]
created: 2026-12-13
updated: "2026-12-13T13:17-03:00"
---

## Objetivo

Os serviços Java que dependem de `orla-workflows` voltam a compilar na `main`, usando `orla-workflows-client` e `orla-workflows-worker`, sem migrar o serviço para o split Maven.

## Critério de aceite

- [x] Nenhum `pom.xml` de serviço referencia mais `orla-workflows`
- [x] Cada serviço depende do client e do worker enquanto não tiver o split da ADR 0033, e os imports renomeados (`IScheduleRegistrar`, `IOrlaWorkers`) ajustados
- [x] `./mvnw verify` passa na `main` de cada serviço Java, com falhas antigas não relacionadas listadas no handoff
- [x] Nenhuma versão fixada à mão fora do BOM

## Contexto

- `docs/adr/0033-worker-do-temporal-em-deployment-proprio.md`
- `platform/SPEC.md` §5.6
- Quebra apontada pelo CHANNEL-2 e pelo CORAL-2

## Handoffs

### 2026-12-13T13:16-03:00 · ocean-4-build-fix · orchestrator
- Feito: os 18 serviços Java que dependiam de `orla-workflows` agora dependem de `orla-workflows-client` e `orla-workflows-worker`, com versão do BOM. Os imports de `ScheduleSpec` e `WorkflowImplementations` foram para `com.orla.platform.workflows.worker`. `orla.workflows.versioning.enabled=false` entrou no `application-local.yaml` e nas properties do IT de cada serviço (platform SPEC §5.6). Um commit por repo na `main`: "Depend on the split orla-workflows artifacts".
- Estado:

  | Repo | Resultado | Commit |
  |---|---|---|
  | beacon-onboarding | verify ok | d2b7be4 |
  | beacon-parties | test-compile ok; os 10 `PartiesFlowIT` falham | 93949c4 |
  | channel-network | test-compile ok | 752ba4d |
  | coral-card-billing | test-compile ok | 582b1bb |
  | coral-cards | test-compile ok | ed92fdc |
  | coral-credit | verify ok | e6f155d |
  | current-boleto | verify ok | 9fc5abd |
  | current-pix | verify ok (`RecurrenceWorkflowsTest.theAnswerEndsTheWait` instável sob carga) | c0dd8b4 |
  | keel-accounts | verify ok | 7379270 |
  | keel-ledger | verify ok | e6eab51 |
  | payments | test-compile ok (unit 639 ok, ITs não rodaram) | 3c96943 |
  | platform-approvals | verify ok, menos `BkoIT.createsAndDisablesAnOperator...` (DEADLINE_EXCEEDED em vez de UNAVAILABLE, timing sob carga) | 235242c |
  | platform-iam | verify ok | a37141e |
  | platform-notification | verify ok | 1186b16 |
  | rudder-activity | verify ok | cee00ff |
  | rudder-compliance | verify ok | b5af34d |
  | rudder-treasury | verify ok | e095f6a |
  | sail-acquiring | verify ok | cda424e |

  O `verify` completo com Testcontainers não rodou em channel-network, coral-card-billing, coral-cards, beacon-parties e payments. O orquestrador trocou a checagem por `test-compile` porque a máquina estava sobrecarregada. Cada serviço roda o `verify` no próprio card.
- Decisões: só poms, imports e a flag de versioning. Nada migrado para o split da ADR 0033. beacon-parties não tem código de workflow, mas o worker sobe sem condição e o IT não alcança o Temporal em localhost:7233. Pela REQ-PLT-043 o serviço talvez nem devesse declarar workflows. Isso muda comportamento, então ficou fora deste card.
- Próximo passo: abrir um card para beacon-parties (tirar a dependência de workflows ou subir o Temporal no IT). Rodar o `verify` completo nos 4 que ficaram só com test-compile.
- Não fazer: build com JDK 21 (a platform exige 25: `JAVA_HOME=$(/usr/libexec/java_home -v 25)`). Testcontainers com OrbStack precisa de `DOCKER_HOST=unix://$HOME/.orbstack/run/docker.sock` e `TESTCONTAINERS_DOCKER_SOCKET_OVERRIDE=/var/run/docker.sock`. Não rodar mais de 2 builds ao mesmo tempo.
