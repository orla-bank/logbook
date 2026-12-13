# Convenções do logbook

O contrato do quadro. Vale para pessoas, para sessões do Claude Code e para o orquestrador. O `make check` e o CI conferem tudo o que está aqui.

## 1. Onde fica cada coisa

- `products.yml`: os quadros (um por produto da [ADR 0040](https://github.com/orla-bank/orla/blob/main/docs/adr/0040-nomes-dos-produtos.md), mais `platform` e `ocean`), os módulos e os repositórios de cada um, e as pessoas (`people`). Está escrito em JSON, que também é YAML válido.
- `products/<produto>/BRIEF.md`: até 40 linhas de contexto do produto, só links.
- `products/<produto>/cards/<PREFIXO>-<n>.md`: um card por arquivo. O ID não tem zero à esquerda (`KEEL-12`) e nunca é reaproveitado.
- `templates/card.md` e `templates/handoff.md`: os modelos.
- `schema/card.schema.json`: o frontmatter em JSON Schema, para quem lê o quadro por máquina.

Um card nunca é apagado nem renomeado. Se não vai mais ser feito, vai para `cancelled`.

## 2. O frontmatter

As chaves e os valores ficam em inglês. O texto do card fica em português. A ordem das chaves é a do template.

| Chave | Tipo | Valores e regra |
|---|---|---|
| `id` | texto | `<PREFIXO>-<n>`, igual ao nome do arquivo |
| `title` | texto | uma linha |
| `product` | texto | o slug da pasta |
| `type` | texto | `feature`, `bug`, `chore`, `spike`, `migration`, `epic`, `decision` |
| `status` | texto | ver a seção 3 |
| `priority` | texto | `p0`, `p1`, `p2`, `p3`; vazio vale `p2` |
| `size` | texto | `s`, `m`, `l`; `l` exige `## Frentes` |
| `tags` | lista | ver a seção 4 |
| `repos` | lista | repositórios do produto, ou os compartilhados (`orla`, `apis`, `platform`, `edge`, `dev`, `e2e`, `deploy`, `infra`); o `ocean` aceita qualquer um |
| `modules` | lista | módulos do produto |
| `legacy` | lista | repositórios antigos do banco digital que o card substitui ou migra |
| `epic` | texto | ID de um card `type: epic`; épico não tem `epic` |
| `depends_on` | lista | IDs de cards de qualquer produto |
| `owner` | texto | login de quem responde pelo card (em `people`) |
| `claims` | lista de mapas | quem está trabalhando agora (seção 6) |
| `blocked_by` | texto | exigido em `blocked` |
| `reason` | texto | exigido em `cancelled` |
| `evidence` | lista | URLs; exigido em `review` e `done` |
| `created` | data | `2026-12-13` |
| `updated` | data e hora | ISO 8601 com fuso: `2026-12-13T14:02-03:00` |

### O YAML aceito

O frontmatter usa um subconjunto pequeno de YAML, e o resto é recusado com o número da linha:

```yaml
title: "Texto com: dois-pontos, aspas \"assim\" ou # entre aspas duplas"
priority: p1
tags: [money, contract]
evidence: [https://github.com/orla-bank/keel-ledger/pull/3]
epic: ""
claims:
  - by: l-furquim
    session: local_ab12
    front: F1
    until: 2026-12-13T18:00-03:00
```

Item de lista não pode ter vírgula, colchete nem espaço nas pontas. Comentário só em linha inteira, começando com `#`.

## 3. Estados

```
backlog → ready → doing → review → done
              ↘ blocked ↗      ↘ cancelled (de qualquer estado)
```

| Estado | Significa | Exige |
|---|---|---|
| `backlog` | assunto, ainda sem critério | — |
| `ready` | pode ser pego | critério de aceite não vazio |
| `doing` | alguém trabalhando | ao menos um claim |
| `review` | PR aberto ou entrega para conferir | `evidence` |
| `blocked` | parado por algo de fora | `blocked_by` |
| `done` | aceito | `evidence`, todo o critério marcado, sem claims |
| `cancelled` | não será feito | `reason`, sem claims |

Transições permitidas: `backlog→ready`, `ready→doing`, `doing→review`, `review→done`, `review→doing`, `doing→ready`, `ready↔blocked`, `doing↔blocked`, e qualquer estado para `cancelled`.

## 4. Tags

Lista fechada:

| Tag | Quando |
|---|---|
| `migration` | sai do banco digital para a plataforma modular |
| `contract` | muda Protobuf, evento ou capacidade em `apis/` |
| `money` | mexe em saldo, journal ou template do ledger |
| `tenancy` | mexe em tenant, RLS ou LegalEntity |
| `security` | chave, segredo, dado pessoal, `card-vault` |
| `regulatory` | norma do BCB, da bandeira ou da LGPD |
| `needs-decision` | depende de decisão financeira, regulatória ou de segurança que agente não toma |
| `docs` | só documentação |
| `infra` | Terraform, Argo CD, célula |

Card com `needs-decision` nunca é sugerido pelo `next` e não deve ser disparado. A decisão vira um card `type: decision`, ligado em `depends_on`.

## 5. O corpo do card

Seções, nesta ordem:

1. `## Objetivo`: uma ou duas frases.
2. `## Critério de aceite`: `- [ ]` verificáveis, até 7 (mais só em `size: l` ou épico).
3. `## Contexto`: **só ponteiros**, como seção de SPEC, ADR, `arquivo:linha` ou card. Nunca copie texto de outro documento.
4. `## Frentes` (opcional): os pedaços que podem andar em paralelo.
5. `## Handoffs`: o diário entre sessões.

### Frentes

```markdown
### F1 · Reserva com hold
- arquivos: services/keel-ledger/src/main/java/com/orla/keel/ledger/usecase/hold
- depende de: —
- [ ] feito
```

Os caminhos partem da raiz da árvore da Orla, com a pasta do repositório. Duas frentes que não dependem uma da outra não podem ter caminhos em que um contém o outro. É isso que deixa o orquestrador rodá-las em paralelo sem dois agentes nos mesmos arquivos.

### Handoff

Quem sai de uma sessão acrescenta um handoff ao fim de `## Handoffs`. Os anteriores nunca são editados.

```markdown
### 2026-12-13T14:02-03:00 · local_ab12 · l-furquim · F1
- Feito: HoldService com reserve e release; testes da entity verdes
- Estado: branch feat/keel-12-hold em keel-ledger, commit a1b2c3d, sem PR
- Decisões: o hold expira pelo TTL do template (ADR 0008)
- Próximo passo: teste com Testcontainers de dois tenants em paralelo
- Não fazer: não mexer no ReverseService, é a F2
```

A frente no cabeçalho é opcional. Os cinco campos são obrigatórios.

## 6. Claim

- O claim diz quem está trabalhando agora. O `owner` diz quem responde pelo card.
- O claim vale para o card inteiro (sem `front`) ou para uma frente. Os dois tipos não convivem no mesmo card.
- O prazo padrão é de 4 horas. Cada handoff renova os claims vivos de quem o escreve.
- Claim vencido equivale a claim livre: quem pega remove o velho no mesmo commit. Um card em `doing` com todos os claims vencidos aparece como "parado" e é oferecido de novo.
- O dono do claim é o par `by` e `session`. Várias sessões com o mesmo login (o orquestrador, por exemplo) não tomam o claim vivo umas das outras, e o handoff de cada sessão sai com a frente do claim dela. Passe sempre `SESSION=`.
- A disputa é resolvida pelo push. Quem chega primeiro fica com o card, e o segundo recebe a recusa no `make take`.

## 7. O que pegar (`next`)

1. O que tem claim meu, vivo.
2. O que está em `doing` com todos os claims vencidos.
3. O que está em `ready`, com todo `depends_on` em `done`, sem `needs-decision` e com algo livre. A ordem é pela prioridade e, no empate, pelo mais antigo.

## 8. Como gravar

Com o `make`, todo comando de escrita parte da `origin/main`, edita, valida o card, faz o commit e o push, e tenta de novo até 5 vezes se o push for recusado. Ele só roda na `main`, sem mudança local em arquivo versionado e sem commit local não enviado.

Sem o `make`, que é o caminho válido para quem edita direto:

1. `git pull --rebase`.
2. Edite o card.
3. Rode `make check`.
4. Faça o commit e o push.
5. Se o push for recusado: `git pull --rebase`. Se houver conflito no mesmo card, confira se alguém pegou o card antes de você e refaça a edição por cima.

O CI roda o `make check` commit a commit, cada um contra o anterior: handoff só se acrescenta, as transições seguem a seção 3, e nenhum card é apagado.

## 9. A página é pública

O quadro é publicado no GitHub Pages, aberto a quem tem o link. Nenhum card leva segredo, dado de cliente, dado pessoal ou conteúdo de contrato com parceiro. O validador recusa chave privada, token do GitHub, chave da AWS, CPF e CNPJ.

## 10. Boas práticas

- Um card é uma entrega verificável. Se não dá para escrever o critério de aceite, ainda é assunto e fica em `backlog`.
- O card aponta, não copia: o SPEC e a ADR continuam sendo a fonte.
- Card grande vira épico com filhos, ou ganha frentes. Uma sessão não deve precisar de mais que o `BRIEF.md` e o card.
- Escreva o handoff antes de o contexto acabar, e não depois.
- Para criar cards a partir de um SPEC ou plano, proponha a lista antes de criar.
