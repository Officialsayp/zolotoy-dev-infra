## Тип изменения

[English](pull_request_template.md) · **Русский**

> Русский перевод исходного документа; технические идентификаторы, команды, исторические даты и границы доказательств сохранены.

- [ ] Документация / ADR
- [ ] Integration configuration
- [ ] Production configuration
- [ ] Deployment / rollback automation
- [ ] Observability / backup

## Безопасность

- [ ] Нет секретов/private keys в коммитах.
- [ ] Public port exposure намеренный и документирован.
- [ ] Предлагаемое не описано как уже deployed.
- [ ] Rollback/data-migration implications документированы при необходимости.
- [ ] Service contracts/ports/health paths из owning service, не догадки.

## Проверка

- [ ] python scripts/check_docs.py
- [ ] git diff --check
- [ ] Relevant Compose/Caddy/Terraform validation (только при наличии/изменении файлов)
- [ ] Live smoke/restore отдельно при реальных environment changes
