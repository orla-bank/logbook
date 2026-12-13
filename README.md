# logbook

O diário de bordo da Orla: o kanban dos produtos em markdown, versionado no GitHub. Pessoas, sessões do Claude Code e o orquestrador leem e escrevem os mesmos arquivos.

- **Quadro:** https://orla-bank.github.io/logbook/ (gerado pelo CI a cada push na `main`, público).
- **Contrato:** [CONVENTIONS.md](CONVENTIONS.md), com as propriedades, os estados, as tags, as frentes, o claim e o handoff.
- **Para agentes:** [AGENTS.md](AGENTS.md).

Um quadro por produto da [ADR 0040](https://github.com/orla-bank/orla/blob/main/docs/adr/0040-nomes-dos-produtos.md), em `products/<produto>/`, com o `BRIEF.md` do produto e os cards em `cards/`. O `platform` reúne a base da plataforma e o `ocean`, o trabalho entre produtos.

## Uso

Requer Python 3.9 ou superior e git 2.28 ou superior, sem dependências.

```bash
make next WHO=<login>              # o que pegar agora
make new P=keel T="título"         # cria um card em backlog
make take ID=KEEL-12 [F=F1]        # pega o card ou uma frente
make handoff ID=KEEL-12 BODY=h.md  # registra onde parou
make move ID=KEEL-12 S=review EV=<url-do-pr>
make brief ID=KEEL-12              # o briefing em JSON para a próxima sessão
make check                         # valida o quadro, como o CI
make board                         # gera a página em _site/
make setup                         # instala o pre-commit com o make check
```

Os comandos de escrita fazem o commit e o push direto na `main`, e só rodam a partir dela. Também dá para editar o markdown à mão: veja a seção 8 do [CONVENTIONS.md](CONVENTIONS.md).

## Publicação

O repositório é público, e o Pages está em Settings → Pages → Source: "GitHub Actions". O job `pages` do CI publica o `_site/` a cada push na `main`.

## Desenvolvimento

`make test` roda os testes. O código fica em `tools/lb/`, só com a biblioteca padrão do Python.
