# Индекс эксплуатационной приёмки — статические production-сайты

[English](operational-acceptance.md) · **Русский**

> Русский перевод исходного документа; технические идентификаторы, команды, исторические даты и границы доказательств сохранены.

Наблюдение 2026-12-10 UTC / 2026-12-11 MSK. Индекс ссылается на профильные источники истины; исторические runbooks — доказательства, а не команды для повтора. Не является утверждением непрерывной работоспособности или сертификатом security audit. До изменений проверяйте фактическое состояние.

## Область и принятые работы

- **SEO и обслуживание:** двуязычные HTML/Markdown, llms.txt, canonical headers, единая Person identity, проверенные деплои; обслуживание Ubuntu и reboot приняты 9 декабря. См. site repos и [retirement evidence](retire-selectel-staging.md).
- **A / P0:** public staging retired, account quarantined, DNS A и отдельный certificate удалены, HTTP 410/TLS reject сохранены, post-retirement backup проверен. Владелец подтвердил удаление Environment; independent admin API недоступен. Сохранить активный Saypix origin.
- **B1–B4:** проверены четыре public main rulesets и required checks; private repo plan limitation остаётся. Immutable verified artifact и transactional rollback Saypix, expanded frontend production smoke, pinned Actions, dependency review, CodeQL, Go security gate и scoped deployment credentials приняты. См. [security](../security.md) и [deployment](deploy.ru.md). Опечатка регистра ветки Environment и гонка видимости artifact исправлены; обычные деплои успешны. [Saypix #60](https://github.com/Officialsayp/saypix/pull/60).
- **C1–C3:** SSH hardening, отсутствие permanent audit sudo, проверенное owner console recovery, stock AppArmor Chrony/Rsyslog enforcing, default reject и response headers приняты. Provider firewall и идентификация owner keys открыты; custom Nginx/SSH AppArmor нет. [C1](vps-security-hardening.md), [C2](nginx-default-reject.md), [security](../security.md).
- **D1:** девять HetrixTools monitors, email/Telegram назначены, scheduled heartbeat наблюдался. Все девять up при последней проверке; deliberate delivery test не проведён. Причина двух минутных monitor incidents неизвестна; это не доказательство VPS outage. [Observability](../observability.md), [E2 incident note](e2-security-drift.ru.md).
- **D2:** зашифрованные daily backups, weekly full checks, 14 local Recovery Sets, расширенное покрытие host-config, внешний freshness heartbeat. Точный remote set 10 Dec 20:02 UTC извлечён; совпали четыре file hashes и 141 public payload files. Доказательство относится к конкретному snapshot до двух финальных accessibility releases. Versioning enabled; deletion resistance, IAM и независимая копия у другого provider не доказаны. Не было remote forget/prune и policy change. [Backups](../backups.md), [recovery health](recovery-health.md), [access review](account-and-backup-access.md).
- **D3:** четыре active lineages, успешный Certbot dry-run, renewal timer и reload hook; actual unattended issuance ещё ожидается. Legacy lego timer disabled. [Certbot recovery](certbot-systemd-recovery.md).
- **E1:** signing DNSSEC zolotoy.dev начат, parent DS pending при последней authoritative check; maxzolotoy.com disabled до последовательной validation. Перед вторым доменом сверить parent DS, DNSKEY, AD validating resolver и site/mail; signed zone не равна validated chain.
- **E2:** CSP enforced, четыре HTTPS hosts HSTS max-age=300. Browser/live checks пройдены, без includeSubDomains/preload. Long max-age deferred. [E2 drift](e2-security-drift.ru.md).
- **E3:** resource observation не обосновало swap, повышение тарифа или дополнительные services. Пересмотреть при OOM/storage/pressure.
- **E4:** частичная проверка аккаунтов/scopes; owner MFA/recovery, исторические keys, effective Selectel IAM открыты.
- **F1:** проверенный 11-file read-only drift baseline совпадает; IaC не исчерпывающий. [Manifest](../../inventory/web-vps-drift.json).
- **F2:** dual-site Ansible bootstrap/idempotence в disposable Ubuntu CI, инвентарь реального защищённого архива, selective payload tools, real local Restic fixture round trip, 9 новых tests и isolated Nginx serving (24 HTTP/TLS responses, 2 rejected TLS names) приняты. Последний тест использовал synthetic archive/test cert на source host. Independent current snapshot, replacement host, production TLS, systemd/backup/CI rebind и измеренный RTO открыты. [Independent rehearsal](independent-recovery-rehearsal.ru.md).
- **F3:** legacy cleanup deferred; без произвольного удаления inactive service configs и rollback material.
- **F4:** targeted gzip уменьшает восемь initial JS/CSS assets на 63,63% после accessibility updates. В шести финальных Lighthouse нет failed numeric accessibility audits. Saypix Performance 76/100/100, frontend 99/99/99; другие три категории 100 во всех прогонах. Неизвестный единичный TBT outlier не обосновывает дальнейшие изменения. [Public audit](public-web-performance.md).

## Следующие этапы

1. Независимое извлечение точного current Recovery Set на доверенном зашифрованном Mac без credentials исходного хоста, с проверенным rehearsal tool.
2. Проверить независимое хранение backup и IAM в disposable repository; разделить routine/recovery/admin и доказать восстановление после удаления без риска production backups.
3. Репетиция на isolated clean Ubuntu с отдельно одобренными host/budget: доверенный TLS, owner access, package/module/service dependencies, release activation, deployment/rollback, backup/monitoring, RPO/RTO.
4. Завершить owner account security, provider firewall, DNSSEC/TLS lifecycle; увеличивать HSTS только после отдельной приёмки.
5. Периодическая эксплуатация по доказательствам. Восстанавливаемый single host не HA; не обещать непрерывность при отказе provider.

Документация не вводит новых платных ресурсов, backend deployment, production config или изменений credentials.
