# Вывод публичного Selectel staging из эксплуатации

[English](retire-selectel-staging.md) · **Русский**

> Перевод исходного документа; даты, технические значения и ограничения сохранены.

Решение владельца 2026-12-09. Статус: **public staging retired; post-retirement backup evidence passed; удаление staging GitHub Environment подтверждено владельцем** (2026-12-09). Не повторять транзакцию.

## Доказательства завершения — 2026-12-09

- [Frontend PR #33](https://github.com/Officialsayp/zolotoy-dev-frontend/pull/33) удалил код публичного staging deploy, сохранил production и local reference fixtures. Последующий [production workflow](https://github.com/Officialsayp/zolotoy-dev-frontend/actions/runs/48274616301) успешен. [Infrastructure PR #2](https://github.com/Officialsayp/zolotoy-dev-infra/pull/2) обновил scope clean-host recovery.
- Reviewed Nginx retirement transaction прошла syntax validation/graceful reload. 68/68 сравнений production responses. Retired hostname HTTP410/TLS handshake reject; старый web tree и account home изолированы в private checksum-verified archive. Dedicated deploy account locked, expired, non-login shell; не удалён.
- Удалена только staging DNS A record. Оба authoritative NS вернули NXDOMAIN; production и другие zone records сохранены. Certbot удалил только отдельную retired certificate lineage; осталось четыре активных. CA revocation не выполнялась. Последующие проверки включили 28/28 public Markdown и четыре TLS hostnames. Оба сайта и origin maxzolotoy.com действуют.
- Temporary privileged access audit account отозван, independent unprivileged sudo check отклонил elevation.
- Offsite backup/Restic check успешно 10:55:10 и 10:55:13 UTC. Post-retirement Recovery Set прошёл local size/SHA-256, exact Nginx comparison, presence обоих production roots, четыре renewal lineage, exclusion retired web tree, TLS live/archive paths и temporary sudo rule. Matching encrypted remote snapshot 10:55:06 UTC, tag `site-recovery-v1`, содержал четыре ожидаемых файла; извлечённый manifest совпал с локальными bytes. Full IDs и protected archive details в private operator records. Новый remote tarball не извлекался независимо и не восстанавливался; это не replacement-host test.
- Владелец подтвердил удаление Environment selectel-staging. Admin API verification недоступна; selectel-production вне scope и сохраняется.

Public retirement и P0 backup checks завершены. Historical staging recovery archive хранится приватно. Его отдельное offsite coverage и retention/destruction policy этой проверкой не установлены. Не восстанавливать retired hostname/credentials из старых backups.

## Исторический baseline до retirement

- origin.zolotoy.dev имел отдельный DNS-only A к shared Selectel VPS. Cloudflare Worker routes в зоне не наблюдалось.
- Последний успешный manual staging workflow 2026-10-18 run 39130464671.
- Staging имел /var/www/zolotoy-dev/releases/current и SSH identity zolotoydeploy. Production: zolotoyprod, /var/www/zolotoy-dev-production/current, separate lock/rollback.
- Nginx имел отдельные HTTP/HTTPS vhosts и certificate lineage. До удаления проверить SANs/renewal scope.
- Site Recovery Sets не включали staging tree. Перед изменением хоста отдельно архивировать. Успех backup job не доказательство full restore.

## Историческая последовательность (только reference — выполнено)

Не исполнять повторно на текущем production.

1. Merge reviewed frontend retirement PR после CI, проверить отсутствие staging deployment. Disable retired Environment и dedicated SSH после проверки distinct production credentials.
2. С temporary authorized root создать root-only recovery archive staging releases/metadata, account auth, exact Nginx и dedicated cert lineage. Verify digest/content без печати private keys. Production offsite backup сохранить.
3. Disable только staging vhosts/deploy access; исключить обслуживание другого production сайта unmatched SNI/Host. Validate Nginx/SSH до reload. Проверить оба сайта, www.maxzolotoy.com и origin.maxzolotoy.com, release IDs, security/noindex, TLS, Markdown. При failure вернуть original config.
4. Удалить только staging A после прекращения serving. Verify authoritative DNS, unchanged apex/mail/verification. Dedicated Certbot lineage удалить через Certbot после исключения active references; не shared certificate.
5. Quarantine staging files/account data вне web root, запретить login. Проверить backup/prune/renewal/recovery dependencies. Не уничтожать permanently recovery archive/history snapshots.
6. Post-retirement backup/check, current config coverage. Public DNS, production endpoints, SSH, timers. Record actual changes, limits, rollback.

## Recovery policy

Clean-host baseline больше не создаёт legacy staging identity/directories. Old-pointer guard намеренно консервативен. Исторические архивы/docs/tests могут содержать пять TLS names; новые recovery восстанавливают только четыре active production hostnames: maxzolotoy.com, www.maxzolotoy.com, origin.maxzolotoy.com, zolotoy.dev. Не устанавливать historical staging Nginx/TLS и не оживлять credentials. Local test fixtures сохранить — они не public environments.

Offline Certbot metadata checker поддерживает explicit production-only mode для новых Recovery Sets; historical mode для пяти имён. Independent replacement-host recovery не проверен. Production DNS, mail, releases, deploy keys, auto rollback вне scope retirement.
