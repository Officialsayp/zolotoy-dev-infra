# Усиление безопасности VPS — наблюдение и приёмка C1

[English](vps-security-hardening.md) · **Русский**

> Перевод исходного документа; даты, технические значения и ограничения сохранены.

**Наблюдалось и реализовано 2026-12-10 на существующем Selectel VPS.** Это эксплуатационные доказательства, не процедура восстановления нового хоста. Не копировать в Git production keys, private recovery IDs, temporary sudo rules или raw auth logs.

## Наблюдавшиеся меры

- Ubuntu 26.04.1 LTS, kernel 7.0.0-48-generic; Nginx/SSH active. Public-address TCP listeners только 22, 80, 443 IPv4/IPv6; остальные — loopback. Effective UFW/nftables: INPUT/FORWARD DROP, OUTPUT ACCEPT, три разрешённых TCP-порта и стандартные stateful/ICMP/DHCP/multicast rules обоих семейств. Provider firewall и независимый IPv6 reachability не проверены.
- SSH и sudoers syntax passed. Password/keyboard-interactive SSH disabled; при исходном audit root key login ещё разрешён (PermitRootLogin prohibit-password). Последующее усиление ниже. Deployment/audit accounts locked passwords, без permanent sudo. Home, .ssh, authorized_keys owner/modes проверены; deploy/Gateway keys различны. Admin keys пересекаются root/maxim, один также deploy. Неидентифицированные keys не удалены/ротированы; owner review остаётся.
- Владелец независимо вошёл как maxim и аутентифицировал sudo до root. Direct root access сохранён до проверки emergency Selectel console и свежего альтернативного admin session.
- Семидневный journal владельца: 104 accepted public-key events, 0 accepted password, около 4 709 Invalid user от 381 source addresses. Счётчики событий, не уникальных атак; доказательства successful unauthorized login нет. OpenSSH PerSourcePenalties min=15s/max=600s, MaxStartups=10:30:100 ограничивают часть unauthenticated traffic, effectiveness не измерена. Fail2ban не добавлялся, SSH port/IP не менялись.

## Реализованные изменения

1. Один Match User block в active SSH config для deploy, zolotoyprod, gateway-audit: DisableForwarding yes, PermitTTY no, X11Forwarding no. Сохранены shell command execution, SCP/SFTP, key auth и admin settings. Проверено 15 user/address contexts до/после каждой transactional change, exact backup, sshd -t, graceful reload, fresh Gateway connections. Оба site deploy clients уже запрещают forwarding и не запрашивают terminal; actual CI/CD совместимость подтвердить обычными следующими deploy, не искусственным release. Gateway restriction с independent timed rollback, отменённым только после свежих unprivileged/sudo connections.
2. Установлены только четыре проверенных Ubuntu AppArmor packages версии 5.0.2-0ubuntu1~26.04.1. Два stock user-namespace sysctl defaults (kernel.apparmor_restrict_unprivileged_userns и kernel.apparmor_restrict_unprivileged_unconfined) runtime=1. AppArmor enabled/active, 178 profiles loaded, 102 enforcing, 2 complain при acceptance. Новых DENIED в кратком окне нет. Independent rollback защищал activation; новые SSH sessions, sudo, Nginx/SSH/Chrony/Rsyslog и smoke прошли до отмены. Действующие main processes Nginx/SSH/Chrony/Rsyslog ещё unconfined при осмотре; enforce profiles Chrony/Rsyslog loaded, не заявлять actual confinement до controlled start/verification. Custom Nginx/SSH profile не создавался, production services не перезапускались ради профилей.
3. Обновлён только tar 1.35+dfsg-4ubuntu0.4 → 1.35+dfsg-4ubuntu0.5 из Ubuntu resolute-security. Exact package plan, availability previous signed repo package, isolated archive create/extract до/после, clean dpkg audit подтверждены. Четыре обычных APT-family updates не применены. Fallback kernels 7.0.0-44/7.0.0-38 сохранены; без autoremove.
4. Temporary Gateway sudoers entry и persistent expiry service/timer удалены до backup. Новое Gateway connection: unprivileged UID, sudo denied, timer absent. Оба release pointers неизменны, пять representative HTTPS 200 с verified TLS, zero failed systemd. Public probes с VPS, не independent regional monitor.

## Восстановление и остаточная область

Существующие root-only backup/prune scripts mode0750. Offsite/check успешно около 05:57 UTC после privilege revocation. Независимо сверены fresh archive length/SHA-256, SSH config и три Nginx files с live bytes, четыре active renewal lineages, оба production trees, новые AppArmor/tar versions. Temporary privilege/rollback units и retired staging tree отсутствуют. Точный new remote Restic snapshot содержит четыре Recovery Set files. Existing local verified retention 14 sets; без ручного remote prune.

Recovery Set 05:57 первоначально не содержал /etc/apparmor.d и /etc/sysctl.d. Gap закрыт в следующем maintenance window: 06:35 UTC включает /etc/apparmor, /etc/apparmor.d, /etc/sysctl.d; все 345 regular files сверены с live bytes/metadata. [Expanded backup evidence](../backups.md). Full clean-host recovery и actual certificate renewal здесь не проверялись. Certbot/offsite timers active; успешный recent Certbot invocation не доказывает issuance. Unattended security origins configured. Journal persistent: SystemMaxUse=200M, SystemKeepFree=1G, MaxRetentionSec=30day; logrotate dry run без ошибок. OOM за наблюдавшиеся 7 дней нет, swap неизменён.

На исходном checkpoint оставались Selectel console/provider firewall, идентификация unused/overlapping admin keys, решение direct root login и ordinary deploys. Console и alternative access позднее проверены. Не расширять permanent privileges и не добавлять постоянный bypass. C1 server-side принят с остаточными проверками; не заявление исчерпывающей безопасности.

C2 впоследствии принят: [default-reject runbook](nginx-default-reject.ru.md).

## Последующие доказательства C1.4–C1.7 — 2026-12-10

После independent emergency console и maxim + sudo поэтапная SSH transaction отключила X11/agent forwarding, выставила LoginGraceTime 30/MaxAuthTries 4, затем отдельно отключила direct root SSH. Exact backups/timed rollback на обоих этапах. Новые maxim/unprivileged Gateway connections успешны, rollback timers отменены, effective policy пяти accounts совпала, fresh Recovery Set/Restic check прошли. В следующем sampled window accepted root SSH не наблюдался. Deploy shell/SCP/SFTP сохранены; последующие обычные production deployments обоих сайтов успешны, подтверждая CI compatibility. Owner key identity/provider firewall/independent account recovery — отдельные gates.

Stock Chrony/Rsyslog AppArmor profiles теперь применяются к running processes после индивидуально контролируемых restarts. Clock sync и actual journal/syslog delivery проверены, новых denials нет в acceptance. Custom Nginx/SSH profile и Fail2ban не вводились. Swap/firewall changes не обоснованы. [Recovery health](recovery-health.ru.md) — независимый backup monitor.
## C1 — проверка источников SSH, 2026-12-11 MSK

**Решение.** При действующей схеме доступа и развёртывания сохранить
разрешение на TCP 22. Для полного списка разрешённых источников пока
нет надёжных данных по всем клиентам. Проверка не меняла VPS и не запускала
развёртывания.

| Клиент | Наблюдавшийся путь | Ограничение по источнику |
| --- | --- | --- |
| Владелец | Новый вход `maxim` по ключу на TCP 22 успешен. Источник IPv4 получен из `SSH_CONNECTION` на VPS. | Наблюдался один адрес, сохранённый приватно. Его постоянство и доступ из запасной сети владельца не проверены. |
| Gateway | Новая задача чтения в регионе `europe` подключилась как `gateway-audit` на TCP 22. Источник IPv4 на VPS совпал с текущим `connectFrom` Gateway. | Gateway сообщает тип `region_shared` и предупреждает, что эти адреса могут измениться без уведомления. Возвращённый Gateway диапазон IPv6 не использовался в проверенном подключении. |
| Saypix production | [Workflow direct-origin](https://github.com/Officialsayp/maxzolotoy-com/blob/8d1703683b465cac01c5710bd0ff8f774f54c2da/.github/workflows/deploy-direct-origin.yml) использует `ubuntu-latest` и [SSH в скрипте релиза](https://github.com/Officialsayp/maxzolotoy-com/blob/8d1703683b465cac01c5710bd0ff8f774f54c2da/scripts/release.py). [Проверенная успешная задача деплоя](https://github.com/Officialsayp/maxzolotoy-com/actions/runs/48778840753/job/149961855562) выполнялась в стандартной группе GitHub Actions. | Общие динамические адреса GitHub-hosted runners. |
| zolotoy.dev production | [Workflow Selectel production](https://github.com/Officialsayp/zolotoy-dev-frontend/blob/deb6b2f37048efb7cd08c2ee76b5c09fac0dbbc0/.github/workflows/deploy-selectel-production.yml) использует `ubuntu-latest`, а [скрипт развёртывания](https://github.com/Officialsayp/zolotoy-dev-frontend/blob/deb6b2f37048efb7cd08c2ee76b5c09fac0dbbc0/scripts/selectel/deploy-production.sh) подключается по SSH/SCP. [Проверенная успешная задача деплоя](https://github.com/Officialsayp/zolotoy-dev-frontend/actions/runs/48777884183/job/149962265218) выполнялась в стандартной группе GitHub Actions. | Общие динамические адреса GitHub-hosted runners. |

На момент проверки список `actions` в GitHub Meta API содержал 5 622
префикса IPv4 и 2 728 префиксов IPv6. GitHub обновляет список еженедельно
и не рекомендует использовать его как список разрешённых адресов. Он
охватывает общие runners, включая задачи за пределами этих двух
развёртываний. Индивидуальные адреса задач CI из SSH-журнала не получены.
Адрес исторического подключения не гарантирует адрес следующего запуска.
[Адреса GitHub-hosted runners](https://docs.github.com/en/actions/reference/runners/github-hosted-runners#ip-addresses)

Действующие правила UFW разрешают TCP 22 для обоих семейств адресов.
На хосте наблюдался публичный IPv4, и оба новых подключения использовали
его. SSH также слушает на IPv6. Пока ограничение по источникам невозможно
обосновать, сохраняйте действующую аутентификацию по ключам и ограничения
учётных записей. [Действующие правила firewall](operational-provider-recheck-2026-12-11.ru.md)

### Условия перехода и откат

1. До назначения окна работ подтвердите стабильные исходящие адреса или
   отдельно согласованные независимые пути для владельца, Gateway и
   обоих production-деплоев. Проверьте новые подключения по этим путям.
   Сохраните точные разрешённые источники IPv4 и IPv6 приватно.
2. Убедитесь, что консоль Selectel доступна независимо от SSH. Оставьте
   открытыми консоль и рабочую SSH-сессию владельца. Снимите нумерованные
   правила UFW, правила ядра и приватную копию `/etc/ufw` и
   `/etc/default/ufw` с владельцами и правами. До правки запустите
   независимый таймер отката. Он должен вернуть сохранённую конфигурацию,
   перечитать UFW и проверить исходные разрешения OpenSSH для IPv4 и
   IPv6. Ту же процедуру можно выполнить через консоль.
3. Проверьте кандидат через dry-run UFW. Сначала добавьте точные
   разрешения, затем уберите общие разрешения OpenSSH. Сохраните остальные
   правила. Успешное подключение при наличии общего разрешения само по
   себе не доказывает, что сработало узкое правило.
4. Пока таймер активен, проверьте новые соединения владельца и Gateway,
   согласованную проверку SSH/SCP обоих deploy-пользователей в условиях,
   соответствующих production, блокировку контрольного источника вне
   списка и публичный HTTP(S). Убедитесь, что штатные проверки развёртывания
   успевают пройти через новые пути до истечения таймера. Уже открытое
   SSH-соединение не подтверждает возможность нового входа. Отменяйте
   откат только после прохождения всех проверок. При сбое сразу верните
   сохранённую конфигурацию UFW или дождитесь срабатывания таймера, затем
   проверьте исходные пути доступа.

[Документация Ubuntu по UFW](https://ubuntu.com/server/docs/firewalls/) и
[консоль Selectel VDS](https://docs.selectel.ru/vds-servers/manage/connect-to-server/)
