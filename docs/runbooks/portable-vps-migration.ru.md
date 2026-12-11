# Переносимый VPS: миграция и аварийное восстановление

[English](portable-vps-migration.md) · **Русский**

> Перевод исходного документа; исторические даты, технические значения, ограничения и команды сохранены.

Статус: **процедура на базе репозиториев; восстановление сайтов с нуля не проверено**. Обновлено 2026-10-31.

**Решение владельца (2026-10-31): отложить все этапы, требующие второго VPS.**

**Обновление 2026-12-09:** одобрен вывод public origin.zolotoy.dev staging. Наблюдения ниже исторические. Recovery не воссоздаёт account, release tree, Nginx vhost, DNS/cert. [Retirement](retire-selectel-staging.ru.md). Production-only Certbot metadata review для новых archives. Полное получение Recovery Set и SHA-256/GZIP независимо доказано с FileVault Mac. Replacement install, staged symlinks, serving smoke, TLS/CI/CD cutover/rollback **deferred, not passed**. Приоритет — безопасный monitoring existing backup timers, freshness, disk, Certbot, release retention. [Operational check](current-vps-operational-check.ru.md).

Связанные источники истины:
- [Saypix recovery](https://github.com/Officialsayp/saypix/blob/main/docs/recovery-runbook.md)
- [Zolotoy Selectel production](https://github.com/Officialsayp/zolotoy-dev-frontend/blob/main/docs/deployment/SELECTEL_PRODUCTION.md)
- [Zolotoy Nginx](https://github.com/Officialsayp/zolotoy-dev-frontend/blob/main/docs/deployment/NGINX.md)
- [Zolotoy TLS recovery](https://github.com/Officialsayp/zolotoy-dev-frontend/blob/main/docs/deployment/SELECTEL_TLS_RECOVERY.md)
- [Backend deployment plan](../deployment-plan.ru.md)

Содержат historical Caddy и later Nginx. **Actual active edge/renewal читать с VPS**, не выводить installed state из Git.

## Текущая точка входа (2026-12-10 UTC)

[Operational acceptance](operational-acceptance.ru.md), [independent rehearsal](independent-recovery-rehearsal.ru.md) для current stage order/evidence. Dual-site bootstrap/guarded selective staging passed disposable Ubuntu CI. Same-host isolated Nginx восстановил public files/reviewed config из synthetic archive, не independent real backup. Full replacement/current independent snapshot open. October observations historical, не restore obsolete staging/Caddy/lego.

## VPS baseline по наблюдению оператора (2026-10-31)

Read-only output владельца; **evidence этого host only**, не independent agent SSH audit/public DNS:

- Ubuntu26.04.1 LTS x86_64; RAM956MiB no swap; root9.8GiB, available5.7GiB.
- Nginx active/enabled, TCP80/443 IPv4/IPv6; Caddy inactive/disabled.
- nginx -t passed; caddy validate passed, **не значит serving Caddy**.
- Active symlinks /var/www/maxzolotoy/current, /var/www/zolotoy-dev-production/current, /var/www/zolotoy-dev/releases/current (последний исторический).
- Docker **not installed**, Compose/backend cannot currently run.
- Timers certbot.timer, maxzolotoy-offsite-backup.timer, maxzolotoy-restic-check.timer; presence **не success**.
- Later inventory zolotoy-dev-certificate.timer installed disabled, отсутствовал только в filtered active schedule. Пять renewal configs тогда; legacy timer disabled до live renewal verification.

### TLS и backup evidence owner output (2026-10-31)

**Operator-provided read-only**, не renewal simulation/public verification/restore drill:

- sudo certbot certificates: 5 valid separate ECDSA Let's Encrypt maxzolotoy.com, www.maxzolotoy.com, origin.maxzolotoy.com, zolotoy.dev, origin.zolotoy.dev, expiry2027-01-28 ~19:29–19:30UTC.
- Loopback HTTPS SNI port443 matching subject/SAN/expiry всех пяти, **не** external DNS/network.
- certbot.timer enabled; service Result=success exit0 без execution timestamp, automatic renewal/install не доказаны.
- Legacy zolotoy-dev-certificate.timer disabled consistent with migration from lego; проверить coverage Certbot before decommission.
- Сервисы `maxzolotoy-offsite-backup.service` и `maxzolotoy-restic-check.service` сообщили Result=success 2026-10-30 около 21:19 UTC. Это подтверждает успешное завершение сервисов, **но не наличие/содержимое свежего offsite snapshot или успешное восстановление**.
- maxzolotoy-config-backup.timer disabled. Newest /var/backups/maxzolotoy/config-*.tar.gz written 2026-10-30 00:02UTC до validity five certs~19:29UTC, не evidence post-migration. Не enable old; verify new job scope.
- 2026-10-30 offsite logs four completions20:19,20:21,20:54,21:19UTC; latest Recovery set complete: 20261030T211925.555690Z bytes: 1402955, Offsite snapshot: cb709afa...; Restic full data check passed21:19:38. Stronger than exit, но coverage/actual command/isolated restore на тот момент unknown.
- Действовавший на момент наблюдения `certbot.timer` использует `authenticator = webroot` и `webroot_path = /var/lib/letsencrypt` для всех пяти имён. Подтвердите выдачу ACME challenge по HTTP на порту 80, фактическое автоматическое продление и reload.
- Follow-up unit maxzolotoy-offsite-backup.service invokes /usr/local/sbin/maxzolotoy-offsite-backup last success2026-10-30 21:19UTC; maxzolotoy-config-backup.service /usr/local/sbin/maxzolotoy-config-backup no invocation start_time=[n/a]. New offsite contents not yet reviewed; logs not coverage proof.
- Последующая проверка `sudo nginx -T` выявила явный location ^~ /.well-known/acme-challenge/ { root /var/lib/letsencrypt; ... } all5 HTTP hosts. Earlier negative grep incomplete. Configured ACME, **не public challenge or future renewal**.
- Latest dir /var/backups/site-recovery/20261030T211925.555690Z/: recovery.tar.gz 1,402,955 bytes, manifest.json 2,113, systemd-unit-states.txt23,756, packages.tsv18,235. Earlier20:19/20:21/20:54. Package inventory only two newest. Local presence, **not contents/manifest semantics/perms/secrets/offsite fidelity**.
- `/usr/local/sbin/site-recovery.py` содержит функции `local`, `restic`, `offsite`, `rotate`, `lock` и ссылки на оба пути backup. Names/path refs design, **не actual coverage**. Local tar plaintext secrets despite encrypted remote.

### Latest local archive verification (owner, 2026-10-31)

- `/var/backups/site-recovery/20261030T211925.555690Z/recovery.tar.gz`: compressed1,402,955; 426 regular files4,180,077 uncompressed. Classification Nginx15, Let's Encrypt39, systemd17, local scripts10, maxzolotoy37, zolotoy-dev-production219, firewall13, SSH14, **0 staging regular**. Categories may overlap/no symlinks, not full validation.
- Dir0700, four artifacts root-owned0600; conventional access restricted, private keys possible.
- Manifest keys bytes, created, excludes, parent_directories, paths, schema, sha256, sites; contents/checksum not yet validated recovered.
- gzip -t exact archive PASS; enumeration maxzolotoy37 regular+1 symlink, frontend219 regular+1 symlink, staging0/0/0. Stream integrity/presence, not destinations/hash/exact content/extraction.
- Investigate intentional staging exclusion/reproducibility via then-existing workflow/current/route. Prioritize independent offsite discovery/list/separate restore, no prod symlinks/runtime changes. Historical staging question superseded retirement.

### Recovery implementation (owner source excerpt, 2026-10-31)

site-recovery.py lines125–210:
- offsite() new local set, verify manifest SHA-256, restic backup --json --tag site-recovery-v1 recovery-set root + /var/backups/maxzolotoy + /var/backups/zolotoy-dev-production. Parse snapshot ID, success only when exists, rotate afterward.
- rotate() validates schema/tar length/hash each existing, deletes oldest completed beyond14; no legacy archives.
- restic(*args) subprocess sources /root/.config/restic/maxzolotoy.env without tracing then restic -o s3.bucket-lookup=dns -o s3.region=ru-1 args. No public example actual env contents.
- check restic check --read-data consistent journal, main() /run/lock/site-recovery.lock.
- Confirms guardrails and uploads, **not full DR**. local() body not supplied, scope review; staging absent.

**Isolated remote restore PASS, owner 2026-10-31:** current VPS exact `cb709afa632b3cc78616c28f91dfadfc0b385235a503f9db73ed780e7b6fc03e` tag site-recovery-v1. Изолированный `restic restore` каталога `/var/backups/site-recovery/20261030T211925.555690Z` во временный `/var/tmp` PASS four files, tar SHA-256 both restored/original local manifests, length, gzip -t, exit success cleanup. No intentional production paths/services/DNS change. Owner output, not independent remote inspection.

**Proven:** encrypted offsite accessible from original host existing creds, named snapshot retrievable, internally consistent 4 files. **Unproven at checkpoint:** clean bootstrap/secrets after loss, tar extraction/install perms/symlinks, serving both sites, staging recreation, unattended renewal, replacement deploy, DNS/rollback. Temp deletion not crypto erasure. Не восстанавливать в `/`, не менять production `current` и не выполнять `restic forget/prune` во время репетиции.

Before portability verify actual Certbot definitions/schedule, authorized nondisruptive renewal test, backup inputs/latest offsite and isolated restore.

Next: independent repository URL/password/S3 custody outside source without GitHub, clean-host both sites, unattended renewal/public HTTPS/DNS/CI/rollback. No raw configs/env/keys.

Existing1GiB/10GiB suitable for observed lightweight web only absent capacity measurement; **not assume Kafka/PostgreSQL/Redis/monitoring/four Go fit**. Size by actual needs.

## Certbot timer, deploy hook и staging evidence (owner, 2026-10-31)

Later read-only:
- certbot.service /usr/bin/certbot -q renew --no-random-sleep-on-renew; start/stop[n/a], timer next **2026-10-31 04:32:14 UTC**, no LAST. Schedule, **not completed renewal/reload**.
- Hook /etc/letsencrypt/renewal-hooks/deploy/20-nginx-reload. Individual renewal no deploy_hook; hook dir supported. root:root0750 executable. Owner-described five lines: #!/bin/sh, set -eu, guarded systemctl is-active --quiet nginx, /usr/sbin/nginx -t, /usr/bin/systemctl reload nginx. bash -n/sh -n PASS. Static logic/syntax, **not actual execution/reload**.
- /var/www/zolotoy-dev/releases/current symlink valid at time. TLS curl --resolve https://origin.zolotoy.dev/_health 200, homepage200 ssl_verify_result=0. Local HTTPS/health, **not full routes/public**. Staging absent archive; then workflow rebuild untested. Historical only.

Next at time: observe actual scheduled Certbot and renewal/reload; approved dry-run validates staging CA, not future automatic prod. Confirm old staging reproducibility (superseded retirement); never publish/overwrite just to test.

## Historical Caddy PR guard (2026-10-31)

At time [frontend #23](https://github.com/Officialsayp/zolotoy-dev-frontend/pull/23) open with observed2026-10-30 Caddy+lego/proposed Automatic HTTPS; conflicts with later owner Nginx active/Certbot five names. Historical alternative, **not live desired**, no Caddy migration/timer changes without fresh audit/authorization. Then staging workflow checks Nginx active; compatible repeat deploy if exact routing/modules/creds.

## Область и границы recovery

- maxzolotoy.com: Officialsayp/saypix static releases /var/www/maxzolotoy/releases, atomic current; both profiles.
- zolotoy.dev: Officialsayp/zolotoy-dev-frontend production /var/www/zolotoy-dev-production/current, historical staging /var/www/zolotoy-dev/releases/current. Selectel production/staging workflows (historic) and Cloudflare tooling; verify DNS/listener.
- Backend Officialsayp/zolotoy-dev-backend developing Go Order; Auth/Notification/Shortener/PostgreSQL/Redis/Kafka planned; no verified production Compose/images.
- Infra owns desired cross-service config/procedure; record deployed from host, not outdated README.

## 1. Собрать evidence до изменений (read-only)

Authorized source VPS:
- OS/arch: cat /etc/os-release; uname -m
- Capacity: free -h; df -hT; lsblk -f
- Services/timers: systemctl --no-pager --type=service --state=running; systemctl list-timers --all --no-pager
- Listeners: sudo ss -lntup
- Edge: sudo systemctl status caddy nginx --no-pager; sudo nginx -t where installed; Caddy validate where installed.
- Releases: readlink -f /var/www/maxzolotoy/current; readlink -f /var/www/zolotoy-dev-production/current; readlink -f /var/www/zolotoy-dev/releases/current (historical).
- Docker: docker ps; docker volume ls only if installed.
- TLS issuer/paths/expiry/renewal units, no private keys.
- Backup schedules/last successful offsite/restore credentials/retention without values.
- Accounts deploy users/FS access/SSH host pins/UFW/provider firewall/perms.
- GitHub Environment names/gating vars/secret names/current SHAs/workflows.
- DNS actual A/AAAA/CNAME/proxy/TTL/origin/mail/verification.

Redact secrets/private operator data. Preserve verified configs/units/firewall/renewal scripts **off-host**; never copy root TLS keys to repos.

## 2. Предпосылки backup/restore

1. Exact known-good commits/immutable release IDs/current pointers; keep old releases.
2. Isolated saypix Restic from ru-1; do **not** assume includes zolotoy.dev/PostgreSQL/Kafka.
3. Frontend prod config/non-reconstructable runtime files saved separately, temp restore.
4. When DB exists consistent PostgreSQL backup + migration/version/restore; Redis persistence per scenario. Single Kafka KRaft not HA, retention not backup.
5. Independent secret store GitHub/DNS/registry/Selectel/S3/encryption; no plaintext Git/chat.
6. Agree RPO/RTO, maintenance window, stateful write freeze/replication. **None proven here**.

## 3. Provision replacement VPS (approval)

- Provider/region appropriate users/integrations, match arch/resources actual services and Kafka/Prometheus logs/backups.
- Supported Linux, non-root SSH, authenticated host keys, key-only, restrictive perms, security updates, firewall. Public HTTP/HTTPS + approved SSH, no DB/Redis/Kafka/metrics/admin.
- Exact required packages based on live audit (Nginx+njs/headers-more or Caddy; Docker only if used), verify new OS versions.
- Release dirs/least-privilege ownership: HTTP reads, deploy no TLS keys/unrelated apps.
- Restore **reviewed** configs/timers/alerts/renewal. [Guarded Ansible](web-vps-bootstrap.ru.md) packages/users, [offline verifier/stager](recovery-archive-staging.ru.md) metadata + explicit private temp extraction; [Nginx installer](nginx-reviewed-restore.ru.md) SHA-approved files/nginx -t/pre-cutover rollback, no keys/timers/reload. [Certbot/systemd review](certbot-systemd-recovery.ru.md) renewal/hook/backup dependencies before separate supervised installation. Partial bootstrap/synthetic tests, **not clean-host success**. Review perms/symlinks/contents securely before install; no blind extract /.

## 4. TLS, CI/CD и website recovery

- Verify actual issuance/renewal each host. .dev HSTS preload → valid TLS before cutover. **HTTP-01 alone usually can't issue new host cert while DNS old.** Verified DNS-01 if supported or secure existing valid cert/key with strict perms + renewal. SAN/hostname, avoid competing ACME. Replace keys if compromise suspected.
- Rebind GitHub Environment host/user/verified SSH host key/private key out of band. Preserve locks/protected branches/approvals. Freeze simultaneous old/new deploy.
- Saypix tested atomic workflow; language routing/apex-www/cache/security/health/site timers.
- Frontend exact-artifact production, no retired staging; canonical/RU EN/demo nested/MSW/sitemap/robots/release/health.
- Test new IP **before DNS** valid TLS:
  curl --resolve maxzolotoy.com:443:NEW_IP -I https://maxzolotoy.com/ru/
  curl --resolve zolotoy.dev:443:NEW_IP -I https://zolotoy.dev/
- Real browser/HTTP relevant Russian/foreign networks, asset sizes/protocol.

## 5. Будущий backend recovery, только после deployment

- Real reviewed pinned Compose/immutable digests, no fabricated images/ports.
- Restore PostgreSQL roles/DB/compatible schema before writers, no blind incompatible rollback; required persistent Redis only.
- Broker config/Kafka replay consistency versus outbox/consumer contracts before publication.
- Private deps then ready services; approved API DNS after smoke; sensitive internal.
- No docker compose down -v/unrestricted volume/image prune.

## 6. DNS cutover/rollback

1. Export current zone/Cloudflare, preserve MX/SPF/DKIM/DMARC/Proton/verification.
2. Only after independent new-host success authorize web A/AAAA/CNAME/proxy; caches/connections mean no zero downtime promise.
3. Verify certs/sites/APIs when present/health/renewal/alerts from multiple networks.
4. Retain old VPS/deploy/backups during rollback window. Stateless failure DNS to known-good origin and/or symlink rollback.
5. **Do not send stateful writes to stale data.** DB rollback consistency/writer isolation/migration/replication.
6. Update actual provider/IP/hosts nonsecret, active edge configs, SHAs, RPO/RTO, tested evidence.

### Protected wrapper audit — limited PASS

2026-10-31 [read-only wrapper inspector](restic-wrapper-dependency-review.ru.md) actual archive, three metadata checks pass, live scripts SHA-256 match. Env root owner-only. Lexical indicators inventory; actual behavior separate.

### Independent macOS Restic retrieval — PASS

Owner independently entered existing S3/Restic credentials MacBook no source SSH, exact `cb709afa632b3cc78616c28f91dfadfc0b385235a503f9db73ed780e7b6fc03e`. Isolated restore all four files temp FileVault, owner terminal matched SHA-256/length/stream GZIP, cleanup. **No inner extraction or secret disclosure.** [Mac evidence](independent-macos-restic-restore.ru.md).

**Closes source dependency for exact snapshot metadata/four files, not whole server service restore.** Remaining unsafe absolute/external/dangling symlinks, package/services, both sites, Certbot, CI, cutover/rollback. No live changes or loosen strict guards.

## 7. Оставшаяся автоматизация (не утверждать наличие)

CI/CD обоих extensive, whole-VPS IaC and tested backend GitOps **not demonstrated**. First backend real Dockerfile/image/readiness/persistent contract/registry choice. Tested Compose, edge generation, staged gates, smoke/rollback only when service meets. No fictitious containers.

**Критерий переносимости:** rehearsed restore both sites/all existing state from Git+independent backups, proven renewal, CI/CD new host, live DNS cutover and tested rollback. До этого documented plan, не seamless migration promise.
