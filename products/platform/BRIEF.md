# Plataforma (PLATFORM)

Base de todo contrato mais o cofre de cartão compartilhado.

## Módulos e repositórios

- Módulos: `organizations`, `catalog`, `saas-billing`, `iam`, `gateway-authz`, `approvals`, `events-hub`, `notification`, `card-vault`
- Repositórios: `platform-approvals`, `platform-card-vault`, `platform-catalog`, `platform-events-hub`, `platform-gateway-authz`, `platform-iam`, `platform-notification`, `platform-organizations`, `platform-saas-billing`
- `platform-card-vault` é compartilhado com Sail e Coral

## Depende de

- —

## Quem depende

- Todos os produtos (base)

## Legado

- `notification`
- `hsm`

## Leia antes

- [ADR 0040](https://github.com/orla-bank/orla/blob/main/docs/adr/0040-nomes-dos-produtos.md)
- [ADR 0005](https://github.com/orla-bank/orla/blob/main/docs/adr/0005-modulos-como-plugins-e-distributions.md)
- [ADR 0006](https://github.com/orla-bank/orla/blob/main/docs/adr/0006-catalogo-de-modulos-por-produto-contratavel.md)
- [ADR 0016](https://github.com/orla-bank/orla/blob/main/docs/adr/0016-eventos-publicos-e-webhooks-pelo-events-hub.md)
- [ADR 0018](https://github.com/orla-bank/orla/blob/main/docs/adr/0018-celulas-plano-de-controle-e-byoc.md)
- [ADR 0023](https://github.com/orla-bank/orla/blob/main/docs/adr/0023-acesso-keycloak-iam-customer-auth.md)
- [SPEC platform-approvals](https://github.com/orla-bank/platform-approvals/blob/main/SPEC.md)
- [SPEC platform-card-vault](https://github.com/orla-bank/platform-card-vault/blob/main/SPEC.md)
- [SPEC platform-catalog](https://github.com/orla-bank/platform-catalog/blob/main/SPEC.md)
- [SPEC platform-events-hub](https://github.com/orla-bank/platform-events-hub/blob/main/SPEC.md)
- [SPEC platform-gateway-authz](https://github.com/orla-bank/platform-gateway-authz/blob/main/SPEC.md)
- [SPEC platform-iam](https://github.com/orla-bank/platform-iam/blob/main/SPEC.md)
- [SPEC platform-notification](https://github.com/orla-bank/platform-notification/blob/main/SPEC.md)
- [SPEC platform-organizations](https://github.com/orla-bank/platform-organizations/blob/main/SPEC.md)
- [SPEC platform-saas-billing](https://github.com/orla-bank/platform-saas-billing/blob/main/SPEC.md)
