# AGENTS.md

Regras para a sessão de agente que trabalha num card do logbook. O contrato completo está no [CONVENTIONS.md](CONVENTIONS.md); leia só a seção de que precisar.

## Ao entrar

1. `git pull --rebase` neste repo.
2. `make brief ID=<ID> [F=<frente>]`: o JSON tem o `BRIEF.md` do produto, o card sem os handoffs antigos e o último handoff de cada frente. É todo o contexto do quadro de que você precisa.
3. Não leia outros cards nem o quadro inteiro. Siga os links do card e do BRIEF só quando o trabalho pedir.

## Antes de trabalhar

- Pegue o card ou a frente: `make take ID=<ID> [F=<frente>] WHO=<login> SESSION=<id>`.
- Se o `take` recusar porque outro ator tem o claim, escolha outro card (`make next WHO=<login>`). Não insista.
- O código fica no repositório do serviço, com as regras de lá (`AGENTS.md` e `SPEC.md` de cada repo). O logbook só guarda o card.

## Ao sair

Saia quando o contexto estiver perto do limite, quando a frente acabar, quando travar ou quando o card acabar. Em todos os casos:

1. Escreva o handoff num arquivo com os cinco campos (modelo em `templates/handoff.md`, sem o cabeçalho, que o comando monta) e rode `make handoff ID=<ID> BODY=<arquivo> WHO=<login> SESSION=<id>`.
2. Depois, conforme o caso:
   - frente entregue: marque `- [x] feito` na frente, faça commit e push do card, e rode `make release ID=<ID> F=<frente>`; o card continua em `doing` para as outras frentes;
   - card inteiro entregue com PR: `make move ID=<ID> S=review EV=<url do PR>`;
   - travou por algo de fora: `make move ID=<ID> S=blocked B="<o que falta>"`;
   - vai parar sem terminar e sem handoff de continuação: `make release ID=<ID> [F=<frente>]`.

3. Limpe o Docker do que a sessão usou nos testes, sem tocar no que outra sessão está usando:
   - `docker compose down -v` em cada stack que você subiu (por exemplo `orla up`);
   - `docker container prune -f` e `docker volume prune -af`: só removem containers parados e volumes sem container, então não atingem testes de outra sessão em andamento;
   - `docker network prune -f`;
   - nunca rode `docker rm -f` em container em execução nem apague imagens, que os outros testes reaproveitam.

Escreva o handoff para quem não viu nada desta sessão: o que foi feito, onde está (branch, commit, PR), o que foi decidido e por quê, o primeiro passo de quem continuar e o que não tentar de novo.

## Nunca

- Decidir regra financeira, regulatória ou de segurança. Ponha a tag `needs-decision`, mova para `blocked`, crie um card `type: decision` (`make new P=<produto> T="..." TYPE=decision`) e ligue em `depends_on`.
- Editar um handoff antigo, apagar ou renomear um card.
- Copiar para o card texto de SPEC, ADR ou código. Aponte para ele.
- Pôr no card segredo, dado de cliente, CPF ou CNPJ. A página do quadro é pública.

## Criar cards a partir de um SPEC ou plano

Leia o documento inteiro, proponha a lista (título, produto, critério) antes de criar e faça uma entrega verificável por card. Trabalho que pode andar em paralelo vira frentes com arquivos que não se cruzam.

## Comandos

```
make next [P=keel] [TAG=money] WHO=<login> [JSON=1]
make new P=<produto> T="título" [TYPE=feature] [S=backlog]
make take ID=<ID> [F=F1] [SESSION=id] [H=4]
make release ID=<ID> [F=F1]
make move ID=<ID> S=<estado> [EV=url] [B="bloqueio"] [R="motivo"]
make handoff ID=<ID> BODY=arquivo.md
make brief ID=<ID> [F=F1]
make check
```
