# Независимая репетиция восстановления и приёмка заменяющего хоста

[English](independent-recovery-rehearsal.md) · **Русский**

> Русский перевод исходного документа; технические идентификаторы, команды, исторические даты и границы доказательств сохранены.

**Статус 2026-12-11:** локальное восстановление принято; см. датированные результаты в конце инструкции. Дополнительная проверка на заменяющем VPS исключена решением владельца. Процедуры ниже остаются справочными для будущих инцидентов.

## Gate A — независимо получить и подготовить файлы

На локальном Mac владельца с включённым FileVault и независимо сохранёнными S3 HTTPS repository URL, S3 credentials и паролем Restic используйте доверенный checkout проверенного полного commit. Не копируйте секреты с исходного VPS во время теста. Предпочтителен отдельный recovery-only key.

    git rev-parse HEAD
    restic version
    python3 -B scripts/rehearse_independent_recovery.py \
      --snapshot FULL_VERIFIED_SNAPSHOT_ID \
      --recovery-set EXACT_RECOVERY_SET_NAME \
      --acknowledge-sensitive-data

Замените placeholders точными независимо записанными snapshot/set identities (не latest). Используйте snapshot после проверенных gzip changes. CLI проверяет FileVault и scratch filesystem, затем выполняет четыре точных Restic dump без lock/cache, с bounded output и timeout. Credential prompts скрыты; не отправляйте значения в чат, GitHub или CI. Raw Restic errors не выводятся. Проверяются SHA-256, размер и GZIP-целостность, подготавливаются оба regular website payloads, копируются ровно 11 allowlisted regular config/script files, совпадающих с утверждённым [drift manifest](../../inventory/web-vps-drift.json) по bytes, archived owner и mode. Nginx tool проверяет четырёхфайловый review plan. TLS private keys, SSH authorized keys, archive symlinks и остальное system tree не извлекаются. Временные данные удаляются. Удаление SSD не является secure erasure; encrypted storage обязателен.

Успех — точное получение данных и staging выбранных файлов, не проверенные Nginx includes, установленные site pointers, runtime services или full host recovery. Baseline mismatch — STOP для review, не перегенерация manifest ради подавления расхождения. Тест не независимый, если credentials получены с source VPS во время него.

Synthetic suite выполняет реальный disposable local Restic round trip, если binary доступен. CI запускает его в Ubuntu 26.04 после clean bootstrap. Реальные backup/secrets не попадают в CI.

## Gate B — одноразовый заменяющий хост (отдельное разрешение хоста/стоимости)

1. Определить потерю без компрометации или подозрение на компрометацию. Во втором случае не доверять скопированным keys, host identity или непроверенным archive executables.
2. Засечь время объявления инцидента; записать recovery point и возраст. Подготовить isolated Ubuntu с достаточным диском без live DNS; проверить console access и новый SSH host fingerprint.
3. Запустить guarded [Ansible baseline](web-vps-bootstrap.md); проверить обе deploy identities, packages/modules, owner SSH и firewall. Не копировать числовые UID/GID вслепую.
4. Stage проверенных configs и site payloads archive tools. Проверить остальные wrapper/includes относительно пакетов; восстановить только необходимые symlinks. [Nginx restore](nginx-reviewed-restore.md) с rollback ДО активации release pointers.
5. Восстановить/перевыпустить TLS по threat scenario. Проверить SAN, key pairing, chain, expiry, challenge webroot и deploy hook. Не возрождать retired staging/legacy Caddy/lego. Без insecure TLS exceptions.
6. Установить оба payloads с проверенными identity/mode; создать новые относительные current links вместо следования архивным. Проверить hostname/SNI на isolated new IP (curl --resolve с доверенным TLS): локали, redirects, origin noindex, demo/MSW, Markdown, release identity, CSP/HSTS и gzip.
7. Согласовать GitHub deployment keys, host pinning, IP/Environment. Доказать обычный release/rollback на replacement host; реальный production settings не менять без отдельного разрешения.
8. Проверить systemd, wrappers и хранение secrets. Backup write/restore на separate disposable repo; не направлять backup второго хоста случайно в рабочий repository. Проверить monitor notification, backup/check timers и Certbot lifecycle.
9. Записать время каждого gate. Имитировать DNS mapping локально. Реальный cutover требует отдельного разрешения, matching TLS и external acceptance. При потере original host rollback означает known-good release/config на replacement, а не несуществующий IP.

## Gate C — доказательства и остаточные риски

Записывайте timestamps и pass/fail, не secrets, private repository URLs, keys или archive contents. Daily backups нацелены на RPO около 24 часов при успешных jobs; actual RPO — возраст последней пригодной точки, может быть больше из-за jitter/failure. До репетиции согласовать RTO target, измерить actual RTO. Isolated serving test не доказывает реальный public cutover. S3 deletion resistance, independent account recovery, отказ provider и account takeover — отдельные gates. Восстанавливаемый single VPS не HA.

## Сохранение выбранного stage на изолированном хосте

После независимого восстановления четырёх точных файлов в protected operator-owned directory на доверенном encrypted storage отдельный offline mode может сохранить оба payload trees и approved config subset. Сначала создать пустой private 0700 parent в /var/tmp, выбрать новое child name:

    python3 -B scripts/rehearse_independent_recovery.py \
      --from-recovery-set /secure/path/RECOVERY_SET \
      --stage-dir /var/tmp/PRIVATE_PARENT/selected \
      --acknowledge-sensitive-data

Этот mode не обращается к S3 и не запускает services. Оставляет web-payload, reviewed-config, nginx-plan.json, review.json (release IDs, counts, explicit safe_to_install=false) только в новой protected stage. Parent — существующий canonical private operator-owned directory; Linux encrypted storage проверяется оператором отдельно. Failed staging очищает только новую destination; существующую не удаляет и не перезаписывает. Четырёхфайловый Nginx plan — вход отдельной проверенной установки, не разрешение apply. Копирование в live site paths и current pointers требуют явного разрешения replacement-host operation.

## Наблюдавшаяся изолированная serving rehearsal (2026-12-10 UTC / 2026-12-11 MSK)

На source VPS без sudo создан disposable fixture archive из реальных 21 Saypix и 120 frontend public release files, 11 non-secret reviewed drift files и synthetic external link. Реальный защищённый Recovery Set и TLS/S3/SSH credentials не читались. Selective staging восстановил все 141 payload и 11 reviewed files. SHA-256 inventories совпали с active public release trees; новые relative current links созданы только в fixture.

Отдельный непривилегированный Nginx использовал восстановленный four-file subset, изменённый только для loopback high ports, temporary paths и generated test certificate с четырьмя SAN. Client явно доверял тестовому certificate и проверял hostname/SNI. Первый nginx -t не прошёл: distribution module includes используют относительные modules/ при изменённом prefix. Ссылка только fixture modules directory на installed package module directory решила проблему. Production config и services не перезагружались.

Итог: nginx -t, 24 HTTP/TLS responses (оба языка, WWW redirects, origin noindex, demo/MSW, Markdown, gzip, CSP/HSTS, четыре HTTP ACME challenge responses и redirects, retired staging HTTP 410) и два rejected TLS handshakes для unknown/retired names. Local process и temporary data удалены. Это serving test из synthetic archive публичных файлов, не clean-host restore и не тест production key recovery, owner access, CI redeploy, S3 authorization или provider DNS cutover.

### Зависимости пакетов и DNS

Четыре reviewed Nginx files включают package mime.types (nginx-common) и три modules-enabled links к libnginx-mod-http-headers-more-filter, libnginx-mod-http-js, libnginx-mod-stream. Воссоздавайте package-managed links установкой пакетов, не переносом archive symlinks. Четыре certificate lineages: maxzolotoy.com, www.maxzolotoy.com, origin.maxzolotoy.com, zolotoy.dev. Webroot /var/lib/letsencrypt. Private keys — отдельный TLS gate.

Те же четыре имени имели A к public IPv4 135.106.186.27, observed TTL 300s; AAAA в запросах не наблюдалось. Перед отдельно разрешённым cutover сверить current authoritative records и DNSSEC. Не менять mail, DKIM, SPF, DMARC, unrelated records, не создавать retired staging. Isolated rehearsal не меняет public records. DNS TTL не гарантирует максимальный outage или propagation time.

## Принятая локальная репетиция восстановления (2026-12-11)

**Объём принят владельцем на основании приватного документа передачи контекста и зафиксированных лабораторных результатов.** Эта документация не выполняет новых испытаний. Владелец явно решил не проводить полную репетицию на другом VPS. Это заменяет исторические открытые этапы локального восстановления выше, но не технические предпосылки будущей реальной миграции.

- Gate A: с Mac с включённым FileVault независимо получены четыре точных файла Recovery Set из снимка 10 декабря 20:02 UTC после gzip без использования исходного VPS. Проверки SHA-256, длины и GZIP прошли; 1 055 элементов архива, включая 110 симлинков. Выбраны 21 файл Saypix, 120 файлов frontend и 11 проверенных файлов конфигурации/скриптов; четырёхфайловый план Nginx прошёл проверку. Ни один архивный симлинк не установлен. Точные идентификаторы снимка/набора и приватные исходные отчёты остаются у владельца. Снимок предшествует финальным релизам доступности; это не свидетельство для произвольного последнего снимка.
- Локальная Ubuntu 26.04.1 ARM64 в UTM с LUKS: реальные восстановленные файлы, нативные модули Nginx, отдельно доверенный лабораторный сертификат, успешные nginx -t и 28/28 проверок HTTP/TLS. Проверены локали, перенаправления, origin noindex, Markdown, demo/service worker, gzip, ACME и отклонение неизвестного TLS-имени.
- Локальная Ubuntu 26.04.1 x86_64 в эмуляции UTM, без проброса портов: проверена контрольная сумма образа; неизменённый Ansible baseline — первый запуск ok=10 changed=4 failed=0, повторный ok=10 changed=0 failed=0. Выбранные файлы перенесены без учётных данных S3; Nginx на loopback и лабораторный TLS. Пройдены 28 проверок выдачи и 46 суммарных проверок HTTP/TLS с тестами релизов. Числа пересекаются; не суммировать их.
- Оба скрипта развёртывания прошли локальную активацию и намеренный сбой после переключения с автоматическим откатом, с адаптацией путей/HTTP к лаборатории. Frontend также прошёл явный откат к архивному релизу. Production-развёртывание GitHub Actions на заменяющем хосте не выполнялось.
- В отдельном локальном Restic резервное копирование, полная проверка данных и восстановление подтвердили побайтовое совпадение всех 152 файлов (141 файл сайтов + 11 проверенных файлов). Локальное сопоставление имён имитировало переключение на заменяющую тестовую точку с доверенным лабораторным TLS; исходная тестовая точка остановлена. Публичный DNS и реальные данные S3 не менялись.
- Обе остановленные VM UTM и оставшиеся тестовые образы удалены 2026-12-11. Временные данные и доступ удалены; дополнительный VPS не создавался.

Локальный объём **закрыт**, но это не полная замена хоста у провайдера и не сертификация HA. Явные значения Gate A safe_to_install=false и full_host_recovery_verified=false остаются корректными. Строгое извлечение всего дерева, выдача публичным CA/production TLS, консоль нового провайдера и доступ владельца, реальное переключение DNS, перепривязка GitHub Environment и удалённый CI-деплой, интеграция production systemd/backup на новом хосте, реальная запись/восстановление S3 с этого хоста, внешние уведомления и измеренный сквозной RTO не проверялись. Ежедневные резервные копии не гарантируют RPO. Не воссоздавайте лабораторию и не заказывайте другой VPS без нового решения владельца. Production, DNS, S3, учётные данные и расходы во время локальных испытаний не менялись.
