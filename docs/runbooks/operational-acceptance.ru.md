# Индекс эксплуатационной приёмки — статические production-сайты

[English](operational-acceptance.md) · **Русский**

> Русский перевод исходного документа; технические идентификаторы, команды, исторические даты и границы доказательств сохранены.

Наблюдение 2026-12-10 UTC / 2026-12-11 MSK; результаты локального восстановления и приёмки документации обновлены 2026-12-11. Индекс ссылается на профильные источники истины; исторические runbooks — доказательства, а не команды для повтора. Не является утверждением непрерывной работоспособности или сертификатом security audit. До изменений проверяйте фактическое состояние.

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
- **E4:** частичная проверка аккаунтов и областей доступа. 2026-12-11 владелец исключил проверку паролей, MFA и восстановления аккаунтов из оставшихся работ; эти проверки не подтверждены и не пройдены. Идентификация исторических SSH-ключей остаётся решением владельца в C1; эффективные права IAM Selectel S3 остаются задачей D2.
- **F1:** проверенный 11-file read-only drift baseline совпадает; IaC не исчерпывающий. [Manifest](../../inventory/web-vps-drift.json).
- **F2:** dual-site Ansible bootstrap/idempotence в disposable Ubuntu CI, инвентарь реального защищённого архива, selective payload tools, real local Restic fixture round trip, 9 новых tests и isolated Nginx serving (24 HTTP/TLS responses, 2 rejected TLS names) приняты. Последний тест использовал synthetic archive/test cert на source host. 2026-12-11 успешно выполнено независимое получение с Mac точного Recovery Set от 10 декабря после gzip. Пройдены локальное изолированное восстановление Ubuntu ARM64 и x86_64, 28/28 проверок HTTP/TLS на ARM64 и 46 суммарных проверок HTTP/TLS на x86_64, идемпотентность Ansible на x86_64, локальный деплой/откат и побайтовое сравнение 152 файлов. **Принято в согласованном владельцем локальном объёме; дальнейшая репетиция на заменяющем VPS не разрешена.** Реальные production TLS, консоль провайдера, интеграция GitHub Actions/systemd/S3 на новом хосте, внешнее переключение и измеренный RTO не подтверждены, а не пройдены. Обе лабораторные VM удалены. См. [независимую репетицию](independent-recovery-rehearsal.ru.md).
- **F3:** legacy cleanup deferred; без произвольного удаления inactive service configs и rollback material.
- **F4:** targeted gzip уменьшает восемь initial JS/CSS assets на 63,63% после accessibility updates. В шести финальных Lighthouse нет failed numeric accessibility audits. Saypix Performance 76/100/100, frontend 99/99/99; другие три категории 100 во всех прогонах. Неизвестный единичный TBT outlier не обосновывает дальнейшие изменения. [Public audit](public-web-performance.md).

- **Документация:** завершена приёмка EN/RU для 92/92 позиций документации во всех пяти репозиториях (двуязычные README учитываются по одному разу). Frontend #52, Saypix #65, infra #30/#31/#32, umbrella #3 и предыдущие изменения документации backend слиты. Применимые проверки CI прошли. Это структурно-техническая и целевая содержательная приёмка, а не исчерпывающая независимая лингвистическая сертификация.

## Следующие этапы

1. Аудит firewall провайдера и слушающих портов только для чтения (C1); исторические SSH-ключи владельца требуют идентификации, а не автоматической ротации/удаления.
2. Проверка IAM S3 и защиты от удаления (D2); одноразовый репозиторий, тестовые записи или изменения политики требуют отдельного разрешения. Не рисковать production-копиями и не считать версионирование неизменяемостью.
3. Проверка доставки уведомлений мониторинга (D1) без прерывания production.
4. Завершение последовательной проверки DNSSEC (E1) и наблюдение фактического автоматического продления TLS (D3); увеличение HSTS только после отдельной приёмки (E2).
5. Проверка устаревших компонентов (F3) до любых удалений; сохранить материалы восстановления.
6. Периодическая эксплуатация по доказательствам и итоговая эксплуатационная приёмка. Дополнительная репетиция на заменяющем VPS и аудит безопасности аккаунтов исключены решением владельца, а не пройдены. Восстанавливаемый одиночный хост не является HA; не обещать непрерывность при отказе провайдера.

Документация не вводит новых платных ресурсов, backend deployment, production config или изменений credentials.
