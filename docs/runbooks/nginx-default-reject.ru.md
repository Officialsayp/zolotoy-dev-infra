# Явный default reject Nginx — runbook C2 и доказательства production

[English](nginx-default-reject.md) · **Русский**

> Перевод исходного документа; даты, технические значения и ограничения сохранены.

**Статус: установлен и принят на production VPS 2026-12-10.**

Наблюдавшийся Nginx 1.28.3 Ubuntu wrapper включает четыре активных HTTP/TLS hostname (maxzolotoy.com, www.maxzolotoy.com, origin.maxzolotoy.com, zolotoy.dev) и выведенный origin.zolotoy.dev HTTP 410/TLS reject. Ранее не было явного default_server. Unknown Host/SNI мог выбрать неявный сайт. Обычная TLS hostname verification обязательна; изменение добавляет server-side reject, не заменяя её.

Изучите [точный snippet](../../config/nginx/default-reject.conf). Это include в существующем http, не standalone nginx.conf. HTTP unmatched host получает 404. Unknown/no-SNI TLS handshake отклоняется без предъявления сертификата другого сайта. Известный SNI с unknown Host получает 404 без контента. IPv4 и IPv6 покрыты. Сохранить HTTP/2 в TLS default для легитимных hosts.

Маршрутизация known-to-known Host намеренно неизменна; политика не требует строгого равенства SNI и Host. Fixture явно проверяет это. Retired hostname сохраняет HTTP 410 и handshake reject, включая HTTP 410 при выборе Host после known SNI handshake. Known-host ACME, redirects, TLS protocols, njs, security headers и app routes не затронуты.

## Проверка до live changes

- Представительная loopback fixture прошла на реальном VPS Nginx 1.28.3: IPv4/IPv6, unmatched/no Host, unknown/no SNI, mixed Host/SNI, retired host, HTTP/2. Временная копия реального wrapper со snippet прошла nginx -t; live wrapper bytes не менялись. Reload production не было.
- Checked-in test читает точный snippet и заменяет только четыре listen directives на isolated loopback high ports. Работает unprivileged с short-lived synthetic cert, без production keys/network targets; очищает fixture process/directory. Запуск:
  ~~~bash
  python3 -B scripts/test_nginx_default_reject.py
  ~~~
  CI дополнительно запускает в Ubuntu 26.04, записывает image digest. PASS не является разрешением установки.
- Перед apply перечитать main, проверить точный SHA-256 candidate, current wrapper/routes hashes, release pointers, Nginx syntax, known HTTP/HTTPS routes и ACME. Не переиспользовать устаревшие baseline evidence при изменении wrapper/routes.

## Защищённая live installation (отдельно разрешённая операция)

1. Обеспечить root access, рабочую независимую admin session и время rollback. Снять baseline response status, Location, body hash, MIME, canonical/Link, cache policy, security headers, HTTP/2, TLS cert verification, release identity и оба live pointers. Реальные representative routes обоих сайтов: Markdown, llms.txt, health, static assets, origin/noindex, www, ACME. Unknown Host/SNI проверять намеренно bounded loopback probes; не отключать TLS verify legitimate endpoints.
2. Сохранить exact prior wrapper bytes, owner/mode/hashes в root-only directory вне include globs. Проверить отсутствие conflicting defaults и уникальную http insertion point. Установить reviewed snippet отдельным root-owned file, один explicit include в http; без wildcard и постороннего vhost rewrite. Staged wrapper nginx -t, atomic replacement, live nginx -t, graceful reload (не restart). Независимый scheduled rollback отменяется только после acceptance.
3. Повторить known-host baseline; требовать точную semantic/byte continuity, unchanged pointers, valid TLS, HTTP/2, known ACME, HTTP404 unmatched Host (включая known SNI/unknown Host), TLS rejection unknown/no SNI, retired410. IPv4/IPv6 locally; loopback не доказывает external IPv6. Public sites отдельно.
4. При mismatch вернуть точный prior wrapper, удалить только новый snippet, syntax/reload/recheck. Timeout/disconnect/unexpected drift — stop/rollback gate. Не перезаписывать concurrent changes другого оператора.
5. Записать applied hashes и smoke evidence; новый verified Recovery Set после удаления temporary sudo rules/timers.

Новых deployment jobs нет, CI не меняет live config и не восстанавливает retired site.

## Live acceptance — 2026-12-10

После merge [infra PR #12](https://github.com/Officialsayp/zolotoy-dev-infra/pull/12) и PASS обоих main workflows перечитан точный snippet из main `455011a668a53bbfa745665246ba359e0af71ea6`. Live wrapper/routing совпали с reviewed baseline. Установлены /etc/nginx/default-reject.conf и один explicit include внутри http после nginx -t staged wrapper. Original wrapper в root-only recovery dir, separate five-minute systemd rollback до замены обоих файлов. Graceful reload сохранил Nginx main PID.

- 148 known-host response signatures совпали до/после, включая GET body hashes, HEAD headers, status, protocol, MIME, canonical Link, redirects, cache, noindex, range/conditional/method, assets, все public Markdown, llms.txt, synthetic known-host ACME challenge. Реальный challenge не менялся; synthetic file удалён. Первый pre-apply diagnostic неверно интерпретировал curl --head как body и остановился до изменений Nginx; замер исправлен до установки.
- Все 14 negative IPv4/IPv6 loopback Host/SNI tests: unknown/no Host, unknown/no SNI, retired hostname, known SNI/unknown Host. TLS rejection проверена по unrecognized_name alert, не только certificate-name mismatch.
- Новое Gateway connection проверило 11 public HTTPS responses и TLS/HTTP2; шесть direct raw TLS HEAD IPv4/IPv6 подтвердили ноль body bytes. Оба pointers без изменений. Timed rollback отменён после independent acceptance. Public probes с VPS; независимый external IPv6/regional monitoring не заявляется.
- Финальные SHA-256 config:
  - `nginx.conf`: `e577c7f7f469ad17e3eae6a8689b0b05e9cab610084606311ea5377552fa26f2`
  - `default-reject.conf`: `a9461cce031ea8123ff58433ca5036dd50db8c04d3fe51319491b114efc40b52`
- Следующее C3 profile change сохранило оба hashes и снова прошло 14 C2 negative tests. [VPS security baseline](../security.md), [backup evidence](../backups.md). Fresh Recovery Set включает оба файла, сверены с live bytes.

Rollback выше — исходная C2 transaction. Для последующих изменений используйте непосредственный pre-change baseline; не восстанавливайте старый wrapper поверх нового reviewed config вслепую.
