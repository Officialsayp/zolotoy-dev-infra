# План резервного копирования и восстановления

[English](backups.md) · **Русский**

> Перевод исходного документа; технические значения, даты и ограничения сохранены.

Статус (2026-10-31): оператор подтвердил **независимый доступ Mac → Selectel S3 snapshot и восстановление четырёхфайлового Recovery Set**; SHA-256, byte length, GZIP integrity PASS. Source VPS не использовался. **Это не clean-host или cross-provider rebuild сайтов.** Replacement-VPS testing отложен до второго хоста.

## Подтверждённый baseline восстановления сайтов (evidence владельца)

- /usr/local/sbin/site-recovery.py создаёт manifest-protected local recovery set и загружает его root плюс /var/backups/maxzolotoy и /var/backups/zolotoy-dev-production в encrypted Restic Selectel S3 (ru-1), tag site-recovery-v1. Job записывает confirmed snapshot ID и сохраняет до 14 local verified sets.
- Set 2026-10-30 21:19 UTC: archive, JSON manifest, package inventory, systemd unit state inventory. Archive включает Nginx, Let's Encrypt, systemd, system scripts, firewall, SSH и оба **production** site paths. Не включает /var/www/zolotoy-dev/ staging.
- Local backup root-owned (dir0700, files0600); unencrypted local tarballs чувствительны даже при encrypted remote Restic.
- 2026-10-31 owner **isolated restore named snapshot** `cb709afa632b3cc78616c28f91dfadfc0b385235a503f9db73ed780e7b6fc03e` в temp dir: четыре файла, archive SHA-256 совпал с local/restored manifests, compressed-stream integrity PASS, temporary dir удалён.
- restic check --read-data success 2026-10-30. Это больше, чем backup exit status, но **не доказывает** recoverability при потере original VPS и credential file.
- Public staging retired 2026-12-09. Historical backups/deploy evidence действительны для дат. Не recreate legacy account/cert/DNS/vhost из старых архивов. Final staging tree отдельно quarantined, offsite coverage не предполагается. [Retirement](runbooks/retire-selectel-staging.ru.md).
- **Post-retirement 2026-12-09:** offsite/check success 10:55:10 и 10:55:13 UTC. Local Recovery Set size/SHA-256, exact три active Nginx files, четыре renewal lineages, оба production roots PASS. Retired web tree, TLS live/archive paths и temporary sudo rule отсутствуют. Matching remote snapshot 10:55:06 UTC, четыре файла, retrieved manifest byte-for-byte. Exact IDs приватно. Independent 2026-10-31 retrieval historical; new full tarball retrieval from other host и end-to-end clean-host restore не проверены.

Для точного scope, evidence limits и migration order [portable VPS recovery](runbooks/portable-vps-migration.md).

## Критическая зависимость: секреты должны пережить потерю VPS

Script sources /root/.config/restic/maxzolotoy.env. Не предполагать доступность после уничтожения VPS. Проверить **независимо, out of band**, что authorized operator без old VPS имеет:

1. Restic repository location, password decrypt, S3 credentials и documented recovery при rotation.
2. Provider console, verified SSH host-key enrollment, GitHub Environment deploy credential rotation/rebind.
3. DNS/CDN admin, current zone export, domain registrar, trusted TLS issuance/restore до .dev cutover.
4. Account/SSH/sudo config и другие **невоспроизводимые** app secrets.

Encrypted password manager/vault с off-host recovery и independent access control. **Не копировать passwords, private keys, certificates containing private keys, tokens или raw secret env files в GitHub, CI artifacts, chat, ordinary docs.** Документировать existence/owner/recovery path, не values. Наличие на VPS не означает выполнение.

## Будущие backend data (не развёрнуты)

Verified production PostgreSQL/Kafka/Redis или backend image deployment на baseline нет. При real state требуются:

- service-owned consistent PostgreSQL backups и restore order;
- infra config/secrets independent secure recovery;
- selected durable state, не восстанавливаемое из source systems;
- explicit Kafka consumer/outbox consistency при event processing.

Redis cache обычно воспроизводим, не sole durable copy. Kafka retention не заменяет consistent DB backup. Не превращать hypothetical components в выдуманные running services.

## Evidence и приоритеты без второго VPS

**Passed (2026-10-31 owner):** independent Mac encrypted metadata, exact snapshot, retrieval four protected files. SHA-256/byte count manifest match, streaming GZIP PASS. Temp dir removed, actual archive не извлечён в live filesystem. [macOS restore](runbooks/independent-macos-restic-restore.ru.md).

**Current VPS priorities:** inspect actual backup-check/offsite timer/last result, local freshness, disk, TLS renewal schedule/evidence, supported offsite retention policy. Bounded read-only status; не activate timers, run jobs, prune/delete snapshots без отдельного review. [Operational check](runbooks/current-vps-operational-check.ru.md).

**Deferred — нет второго VPS/разрешения:** clean Ubuntu rebuild, full tar symlink classification для staging, Nginx/Certbot/systemd restore, end-to-end smoke обоих сайтов, GitHub deploy на replacement, controlled DNS cutover/rollback. **Unverified**, не passed/waived. Возобновить при disposable host без production modifications.

**Открыто на existing VPS в исходном checkpoint:** actual unattended Certbot renewal, non-disruptive release retention/locking alignment, backup cadence и S3 retention monitoring. Без automatic deletion в read-only audit.

## Расширенный scope config recovery — 2026-12-10 (D2.1)

Reviewed /usr/local/sbin/site-recovery.py against observed SHA-256. Ровно три пути в BASE_PATHS и local required-path list: etc/apparmor, etc/apparmor.d, etc/sysctl.d. Existing schema, credentials, deploy/recovery locks, local rotation/offsite unchanged. Новые directories только root-owned dirs/regular files, без symlinks/hardlinks/group/other write. Actual candidate local() с isolated ROOT/STATE под existing locks, без real backup dir/remote upload/rotation. Verify archive size/hash, все 345 new regular files byte-for-byte, owner/mode, C2 и оба production roots. Install atomic replacement, previous source root-only.

Script SHA-256 before:
`07ad254983c86fa8595add65de6154499924894453c67165e2bb45a9983f9af4`.
After:
`b8f3297e76d31f859a5562c26fc5f09ff551fb2132e0a6b07426eef4674472ec`.

После C2/C3 acceptance temporary sudo/expiry units удалены до offsite. Offsite/full check fresh success 06:35:56 и 06:36:01 UTC. New 1,546,746-byte archive SHA-256/size, exact SSH, четыре Nginx files, updated recovery script, 345 files owner/mode, четыре lineages, оба roots, AppArmor/tar versions. Temporary privilege/rollback units и retired staging отсутствуют. Exact remote snapshot содержит четыре files; full read-data PASS. Archive inspector independently accepted 1,047 entries (782 regular, 156 dirs, 109 symlinks) metadata-only. **Не extraction/clean-host approval**; symlink targets не validated for extraction.

Pre-backup metadata: 48 tagged recovery snapshots за 42 UTC dates, 70 total. Raw-data stats estimate 69,028,293 unique referenced compressed bytes, 498 blobs. Не S3 billable size/retention. Local rotation сохранила 14 validated sets. Remote forget/prune/deletion, policy/credentials не менялись. Original scope сохранён, включая exclusion password hashes/Restic credentials. Temporary privileges удалять до maintenance backups; не restore transient admin units.

Remaining D2 на том checkpoint: external freshness, provider IAM/retention/versioning/deletion resistance, independent owner recovery access recheck, periodic rehearsal. Scope change не разрешает auto remote deletion/paid infra.

## Правило перед deployment

Миграция, делающая rollback unsafe, требует backup/restore assessment. Никогда docker compose down -v/delete stateful data в routine rollback. Не обещать auto rollback несовместимых schema migrations.

## Recovery health monitoring — 2026-12-10

Daily/weekly jobs теперь отдельная local freshness assessment и external private heartbeat. First provider acceptance и subsequent scheduled heartbeat observed; delivery owner verification остаётся. После privilege revocation final 15:18 UTC offsite/full check success. Exact remote archive SHA-256 match local, шесть reviewed monitoring files + active SSH, expected owners/modes. Temporary privileges/heartbeat credential отсутствуют. S3 versioning enabled; Object Lock/lifecycle not configured. ACL no public group grant, policy no wildcard-principal Allow; effective IAM deletion permissions unknown. Read-only retention dry run 51 tagged snapshots: keep20/remove31 (14 daily/8 weekly/6 monthly). Actual deletion/retention/access key/bucket policy не менялись. Exact IDs private. [Recovery health](runbooks/recovery-health.ru.md) — implementation, restore dependency, gates.

## D2 — дизайн защиты от удаления и текущая recovery recheck

Post-E2 18:36 UTC Recovery Set uploaded, fully checked, retrieved SHA-256 match после sudo revoke. Old Mac evidence historical. Owner подтвердил Email и Telegram в assigned list; deliberate end-to-end outage/recovery delivery test не выполнен. Separate S3 routine/recovery/maintenance identities proposed, not installed. Live policy/credentials/lifecycle/Object Lock/deletion unchanged. [Account and backup access review](runbooks/account-and-backup-access.ru.md): disposable repository acceptance и independent restore gate.

## D2 — post-gzip Recovery Set acceptance (2026-12-10 20:02 UTC)

После accepted F4 routing change и ordinary frontend #47 deploy temporary sudo/expiry timer удалены, audit password locked. Existing offsite/full check success 20:03:13 и 20:03:31 UTC. Четыре exact remote files (recovery.tar.gz, manifest.json, packages.tsv, systemd-unit-states.txt) retrieved, SHA-256 match local. Десять reviewed Nginx/SSH/monitoring files match bytes/owner/mode. Protected archive 1,055 entries, 110 symlinks. Website-only inspector identified/compared 141 active regular website files (21 Saypix, 120 frontend) byte-for-byte retained release dirs. Exact ID private. Credentials/provider IAM/retention/deletion unchanged. Recovery Health healthy. Это actual archive verification на source VPS, не independent off-host recovery/full replacement install. Later ordinary releases покрывает existing scheduled backup mechanism; evidence относится только к specific observed snapshot.
