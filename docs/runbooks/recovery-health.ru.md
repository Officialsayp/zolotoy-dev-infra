# Контроль состояния резервного восстановления и внешний heartbeat

[English](recovery-health.md) · **Русский**

> Перевод исходного документа; даты, технические значения и границы доказательств сохранены.

Наблюдалось и внедрено на существующем VPS статических сайтов 2026-12-10. Это несекретное описание проверенной действующей реализации, а не автоматический установщик или доказательство восстановления чистого хоста.

## Контракт

- Существующие backup jobs неизменны: offsite ежедневно, проверка целостности еженедельно.
- Отдельная systemd oneshot-служба читает атомарные root-only status files, созданные site-recovery.py. Проверяет результат текущей операции, время последнего успеха и активность таймеров. Отсутствие, неверный формат или устаревание состояния приводят к отказу (fail closed).
- Допустимый возраст последнего успеха: 28 часов для offsite и восемь дней для integrity check; зафиксированный сбой означает unhealthy даже при недавнем успехе. Таймер каждые 15 минут. Это ограниченная задержка обнаружения, не мгновенная сигнализация сбоя backup.
- Экспортируется только очищенный JSON в /var/lib/site-recovery-health/health.json, root:gateway-audit 0640, родитель 0750. Audit account без sudo и не может менять отчёт.
- При успешном завершении health service независимая dynamic-user oneshot проверяет healthy и возраст отчёта не более 120 секунд, затем отправляет HTTPS heartbeat. Нет публичного endpoint, загрузки метрик, отправки snapshot IDs или постоянного агента.
- HetrixTools monitor: VPS Recovery Health, heartbeat timeout 1800 секунд плюс grace 900 секунд, private report, существующий список контактов email. Provider принял первый heartbeat и следующий автоматический плановый heartbeat; монитор UP. Фактическая доставка уведомлений остаётся этапом приёмки владельца. Не вызывайте реальный сбой production backup для проверки оповещения.

## Несекретные исходники и соответствие установленным путям

Файлы reference — точные проверенные live scripts/units на момент фиксации:

- [Скрипт проверки состояния](../../scripts/recovery_health.py) → /usr/local/sbin/maxzolotoy-recovery-health (root:root 0755).
- [Проверка допуска heartbeat](../../scripts/recovery_heartbeat_check.py) → /usr/local/sbin/maxzolotoy-recovery-heartbeat-check (root:root 0755).
- [Сервис проверки состояния](../../config/systemd/recovery-health/maxzolotoy-recovery-health.service), [таймер](../../config/systemd/recovery-health/maxzolotoy-recovery-health.timer), [сервис heartbeat](../../config/systemd/recovery-health/maxzolotoy-recovery-heartbeat.service) и [OnSuccess drop-in](../../config/systemd/recovery-health/maxzolotoy-recovery-health.service.d/10-hetrixtools-heartbeat.conf) → соответствующие пути /etc/systemd/system (root:root 0644).
- [Тесты с фикстурами](../../tests/test_recovery_health.py) покрывают healthy, failed, stale, unavailable, disabled, future state и freshness gate heartbeat.

Перед установкой на другом хосте проверьте действующую схему status, имена timers, audit group и совместимость sandbox. Recovery Set включает scripts и systemd config. Отдельно предоставляемый heartbeat credential намеренно не входит в архив; не помещайте его в Git, CI, логи или чат. Авторизованный оператор должен заново предоставить credential или создать private monitor через независимый маршрут восстановления.

Источник systemd LoadCredential — /root/.config/hetrixtools/recovery-heartbeat.curl (root:root 0600, родитель 0700). Содержит только выданный provider HTTPS heartbeat URL в формате curl config. Не включайте OnSuccess drop-in до предоставления credential. Проверьте файлы и digests, выполните systemd-analyze verify и fixture tests до разрешённой установки. Merge в репозиторий не подразумевает production apply.

## Проверка оператором

- Проверьте Result, ExecMainStatus, ExecMainExitTimestamp health/heartbeat service и активность health timer.
- Прочитайте очищенный отчёт через существующий непривилегированный audit account. Подтвердите свежий timestamp и healthy.
- Убедитесь, что provider last_check обновляется, монитор UP и назначен правильный contact list. HTTP 200 от curl сам по себе не доказывает принятие provider.
- Для теста доставки используйте contact-test function provider; не останавливайте production backup и не изменяйте реальные success files.
- При сбое службы изучите очищенные причины и systemd journal; не повторяйте вслепую, не обходите freshness condition и не отправляйте ручной heartbeat для сокрытия реального сбоя backup.

Для разрешённого rollback сначала согласуйте pause/removal внешнего heartbeat monitor, чтобы избежать ложных alerts. При удалении компонента stop/disable health timer, остановите новые службы, удалите только проверенные новые unit/drop-in/scripts, затем daemon-reload. Сохраните существующие offsite/check units, root-only backup state и все snapshots. Heartbeat-only rollback может удалить drop-in и sender, сохранив local health monitoring. Обращение с credential отдельно; не выводите содержимое.

## Ограничения

Versioning существующего S3 bucket наблюдался enabled; Object Lock config и lifecycle policy не возвращены. Local rotation сохраняет 14 проверенных sets; remote forget/prune в проверенном wrapper не настроен. Это не доказательство immutable backups, deletion resistance, billable size или независимого operator access. См. [backup plan](../backups.md).
