PYTHON ?= python3
LB = $(PYTHON) tools/logbook.py
LB_VARS := P T TYPE S ID F SESSION H EV B R BODY WHO TAG JSON BASE NOW OUT
unexport $(LB_VARS)
lb_quote = '$(subst ','\'',$(value $(1)))'
lb_args = $(foreach v,$(LB_VARS),$(if $(value $(v)),$(v)=$(call lb_quote,$(v))))

.PHONY: help next new take release move handoff brief check board test setup

help: ## Lista os alvos
	@grep -E '^[a-z-]+:.*## ' Makefile | sed 's/:.*## /\t/'

next: ## O que pegar agora — [P=keel] [TAG=money] [WHO=login] [JSON=1]
	@$(LB) $@ $(lb_args)

new: ## Cria card — P=keel T="título" [TYPE=feature] [S=backlog]
	@$(LB) $@ $(lb_args)

take: ## Pega card ou frente — ID=KEEL-12 [F=F1] [SESSION=id] [H=4]
	@$(LB) $@ $(lb_args)

release: ## Solta o claim — ID=KEEL-12 [F=F1]
	@$(LB) $@ $(lb_args)

move: ## Muda o estado — ID=KEEL-12 S=review [EV=url] [B="bloqueio"] [R="motivo"]
	@$(LB) $@ $(lb_args)

handoff: ## Registra o handoff — ID=KEEL-12 BODY=arquivo.md
	@$(LB) $@ $(lb_args)

brief: ## Briefing em JSON para a próxima sessão — ID=KEEL-12 [F=F1]
	@$(LB) $@ $(lb_args)

check: ## Valida o quadro — [BASE=ref]
	@$(LB) $@ $(lb_args)

board: ## Gera a página em _site/
	@$(LB) $@ $(lb_args)

test: ## Roda os testes
	@$(PYTHON) -m unittest discover -s tests

setup: ## Instala o pre-commit com o make check
	@printf '#!/bin/sh\nexec make -s check\n' > .git/hooks/pre-commit && chmod +x .git/hooks/pre-commit && echo "pre-commit instalado"
