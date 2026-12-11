# E4 — восстановление аккаунтов и D2 — проверка устойчивости backup к удалению

[English](account-and-backup-access.md) · **Русский**

> Перевод исходного документа; даты, технические значения и границы доказательств сохранены.

Наблюдение 2026-12-10. Это read-only audit аккаунтов и предлагаемая recovery architecture, не разрешение создать bucket, ротировать credentials, применять IAM rules или удалять objects. Никогда не храните credentials, backup codes, private keys, recovery phrases, MFA QR codes или raw S3 config в репозитории.

## Проверенные меры

- Cloudflare user details вернул two_factor_authentication_enabled=true. Token inventory вернул 403; token verification через user-token endpoint вернул 401, при этом разрешённые zone/user operations работали. Не выводите scope/validity OAuth/API token из unsupported/denied endpoints. Расширение прав не запрашивалось.
- GitHub public API вернул custom deployment branch policy для saypix/direct-origin и zolotoy-dev-frontend/selectel-production: строго main (branch), administrative bypass disabled. Ранее ошибочный регистр Main исправлен в saypix, последующий production deployment успешен. Account MFA, sessions, tokens и recovery methods не доступны текущему GitHub connector.
- HetrixTools вернул restricted API access к шести операциям: v3 Ping, v3 GET Contact Lists, v3 GET Uptime Monitors, v3 GET Uptime Report, v2 Add Uptime Monitor, v2 Edit Uptime Monitor. Per-asset restriction не сообщалось. Это не read-only credential; write privileges намеренны при настройке monitor. Рассмотрите сужение, когда управление больше не нужно. Не отзывайте активный credential вслепую.
- Managed ED25519 fingerprint Gateway совпал с единственным authorized key непривилегированного gateway-audit login. SSH password locked, независимый sudo -n probe после обслуживания отклонён. Это не доказательство MFA или session settings самого Gateway account.
- Обе deploy identities отделены от owner/audit access. Не удаляйте исторические owner keys, пока владелец не идентифицирует их и не подтвердит независимый новый login и provider console access.

## Приёмка только владельцем (записывать статус, не секреты)

Для GitHub, Cloudflare, Selectel, Proton Mail, Gateway и HetrixTools: проверить включённые second factors где поддерживаются, backup recovery methods, известные sessions/devices, security notifications и authorized apps. Предпочитать passkeys/security keys и независимые recovery methods при доступности. Recovery codes — в encrypted vault с независимым маршрутом доступа. Не принуждать logout и не сбрасывать работающий factor в рутинном тесте.

- GitHub: [authentication settings](https://github.com/settings/security), [SSH keys](https://github.com/settings/keys), [applications](https://github.com/settings/applications). Проверить account security и unused keys/tokens без раскрытия значений.
- Cloudflare: profile authentication, API-token permission/resource scope в dashboard. Сохранять активную DNSSEC operation, не отзывать integration, необходимую для staged acceptance.
- Selectel: account security, project roles, service-user identity, S3 key scope, bucket policy, emergency console access.
- Proton Mail: account recovery/authentication независимо от VPS. Email recovery должно пережить потерю сервера.
- Gateway/HetrixTools: provider account security settings и connected app sessions отдельно от проверенного server/API scope.

Отмечать PASS только по реальному owner/provider evidence. Не запрашивать passwords, recovery codes или key material в чате. GitHub рекомендует хотя бы два authentication methods и secure offline recovery: [account security guidance](https://docs.github.com/en/code-security/tutorials/implement-supply-chain-best-practices/securing-accounts).

## D2 — предлагаемое разделение credentials, ещё не внедрено

Существующий private Selectel S3 bucket: versioning enabled, Object Lock/lifecycle policy не наблюдались, нет public group ACL grants и observed wildcard-principal Allow policy. Не доказывает deletion resistance/effective IAM. Production Restic client не должен иметь неограниченные bucket administrator permissions только ради backup/check.

Selectel оценивает project/account role до bucket policy. Роль s3.user можно сочетать с bucket-specific policy: [access model](https://docs.selectel.ru/s3/about/manage-access/), [bucket policy operations](https://docs.selectel.ru/s3/buckets/bucket-policy/about-bucket-policy/).

Предлагаемые отдельные identities при условии совместимости provider/Restic:

1. Routine VPS client: только нужные list/read/write для реального Restic repository prefix. Разрешить normal lock creation/removal только по необходимости; запретить permanent object-version deletion, bucket/policy/versioning administration и governance bypass. Полный запрет DeleteObject может сломать Restic lock cleanup. До применения установить точную поддерживаемую семантику role/policy.
2. Independent recovery client: read/list, при необходимости version-specific read/list; без routine mutation. Restic --no-lock для поддерживаемых read-only операций.
3. Maintenance/admin identity: off-host, securely controlled, отдельно разрешаемая destructive maintenance. Не копировать на VPS. Не автоматизировать remote forget/prune до review политики/retention. Restic описывает отдельное administrative maintenance для append-only: [Restic retention security](https://restic.readthedocs.io/en/stable/060_forget.html).

Versioning не равно immutability. Default Object Lock всех Restic objects может мешать lock cleanup и maintenance; Compliance retention не обходится до срока. См. [Selectel Object Lock](https://docs.selectel.ru/s3/buckets/object-lock/). Рассмотреть отдельно защищённую recovery copy вместо blanket retention существующего working repository.

## План приёмки на disposable test repository

Требуется отдельно утверждённая область storage и назначенный independent operator. Не менять production bucket, existing backup, version или credential ради тестов.

- Зафиксировать actual principal, project role, allowed actions и test prefix приватно. Минимальная policy по поддерживаемому provider syntax.
- Инициализировать только disposable repository с synthetic non-secret files. Доказать routine backup, lock cleanup, check и retrieval.
- Доказать, что routine identity не может удалить protected data/snapshot version, администрировать versioning/policy или обойти retention. Destructive negative tests только synthetic objects, никогда production snapshots.
- Доказать отдельному recovery identity возможность list/retrieve original data с точным SHA-256 с независимого хоста.
- Зафиксировать provider version-storage cost и retention behavior. Restore старой версии после имитации удаления synthetic object.
- Только после PASS подготовить отдельно разрешённую credential/policy migration с backup, rollback и health-monitor acceptance. Production jobs/credentials пока неизменны.

## F2 — независимость recovery

Mac restore 31 октября успешен для конкретного исторического snapshot; см. [independent restore](independent-macos-restic-restore.md). Recovery Set 10 декабря 18:36 UTC получен и проверен на существующем VPS после E2 и отзыва temporary privilege. Повторить независимый Mac test для нового точного snapshot и четырёхфайлового Recovery Set с независимо сохранёнными от VPS credentials. Не использовать старый snapshot ID для заявления текущего recovery. Точный ID и manifest владелец хранит приватно.

Повторная проверка не требует ещё одного сервера. Full replacement-host rehearsal не подтверждён: нужен отдельно согласованный disposable host, package/bootstrap plan, reviewed archive staging, deploy credential rebind, private TLS recovery, smoke и rollback. Не менять live DNS, не направлять production traffic на test host.

## Текущая подготовка recovery

Post-gzip four-file remote retrieval 20:02 UTC и сравнение 141 файла заменили наблюдение 18:36; см. [backup evidence](../backups.md). Новый [independent rehearsal](independent-recovery-rehearsal.md) объединяет exact snapshot retrieval и selective staging; local Restic round trip, Ubuntu CI и same-host isolated serving fixture прошли. Текущий off-host Mac test, IAM negative tests и full replacement-host recovery остаются открыты.
