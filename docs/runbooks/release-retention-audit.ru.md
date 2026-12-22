# Аудит хранения релизов только для чтения — три независимые схемы развёртывания сайтов

[English](release-retention-audit.md) · **Русский**

Статус (2026-10-31): проверены исходники развёртывания GitHub и вывод VPS только для чтения. Существующий `site-releases-prune.timer` включён; соответствующий сервис последний раз успешно выполнялся 2026-10-25 в режиме `--apply`. Его журнал не содержит записей `DELETE:`, поэтому свидетельства не доказывают удаление какого-либо релиза. Этот аудит не разрешает ни дополнительные удаления, ни изменения действующего таймера.

## Свидетельства на 2026-12-09 (B2)

Приведённый ниже исторический инвентарь 2026-10-31 предшествует выводу публичного staging из эксплуатации. См. [свидетельства вывода из эксплуатации](retire-selectel-staging.ru.md). Не воссоздавайте выведенные из эксплуатации учётную запись staging, дерево файлов, сертификат или DNS-запись.

Оператор проверил фактическую конфигурацию скрипта хранения production-релизов: KEEP=5, минимальный возраст 30 дней, защищённые релизы перечислены в отдельных keep-файлах сайтов; используются те же постоянные пути flock, что и в обеих схемах production-развёртывания. Учётная запись развёртывания saypix имеет необходимый доступ к своему корню релизов и блокировке; Python 3 и curl доступны. Настройки хранения и права доступа не изменялись.

[saypix PR #53](https://github.com/Officialsayp/maxzolotoy-com/pull/53) ввёл проверенный неизменяемый CI-артефакт, строгие проверки архива и манифеста, повторное использование SHA-каталога только для идентичных файлов, атомарную активацию и дымовые HTTPS-тесты/откат внутри блокировки. Существующая схема релизов и общая блокировка сохранены. См. [инструкцию развёртывания](https://github.com/Officialsayp/maxzolotoy-com/blob/9b0a984c02fede009992dcc8b18748cf76af03f3/docs/direct-origin-deployment.md).

Свидетельства приёмки:

- CI PR успешно завершился, включая изолированные тесты релизов, проверку Nginx, побайтовое сравнение выгруженного и скачанного артефакта, Chrome и WebKit.
- [Production workflow 48313678035](https://github.com/Officialsayp/maxzolotoy-com/actions/runs/48313678035) успешно завершился после слияния PR владельцем. Задача развёртывания скачала точный проверенный артефакт (ID 16291132060, попытка 1).
- Релиз: `9b0a984c02fede009992dcc8b18748cf76af03f3`. Предыдущий: `be84ee91d91d2f0902649acbf0353cebe5de01ff`. Журнал развёртывания сообщил SHA-256 архива `b53d8f4477d7da580998f8d1c24aa44c2d820638d050e1e9bf424030d431ca80` и успешную активацию в 13:34:27 UTC. Это digest tar.gz, а не digest ZIP-артефакта GitHub.
- Независимая непривилегированная SSH-проверка только для чтения подтвердила, что current разрешается в новый SHA-каталог, а все 21 развёрнутый файл (суммарно 323815 байт) совпадают с точным инвентарём зафиксированного dist, длинами и Git blob-хешами. Маркера ожидающего отката не осталось. Локальная побайтовая дымовая проверка TLS/HTTP вновь прошла; публичная дымовая проверка тоже завершилась успешно.
- Откат, обработка сигналов, отклонение устаревших релизов и конкуренция за блокировку проверены изолированными тестами. Намеренно неисправный релиз в production не развёртывался. Восстановление после SIGKILL/потери питания и доступность ранее использованных неизменяемых ресурсов между релизами — документированные ограничения, а не доказанные гарантии.

В ходе этой приёмки не выполнялись дополнительная очистка, изменения конфигурации хоста, DNS, TLS или привилегий. Действующая политика хранения остаётся в силе.

## Свидетельства на 2026-12-09 (B3)

[Frontend PR #34](https://github.com/Officialsayp/zolotoy-dev-frontend/pull/34) расширил существующую транзакцию дымовой проверки production, не меняя активацию, блокировки, откат, SSH или конфигурацию Nginx. Новые архивы должны содержать все двенадцать публичных Markdown-документов и llms.txt. Дымовая проверка контролирует точные байты ответа, MIME, canonical Link, GET/HEAD, политику публичного robots, обнаружение HTML/llms и идентичность релиза в пределах существующего ограничения 120 секунд. Исторические релизы без машиночитаемых документов сохраняют исходный контракт; неполные наборы отклоняются безопасным отказом.

Свидетельства приёмки:

- CI PR прошёл, включая 18 тестов production-транзакций и 6 регрессионных тестов восстановления TLS. Изолированные сбои, охватывающие отсутствующий контент, недопустимые MIME и канонические ссылки, неверные байты, непустой HEAD, noindex и отсутствие обнаружения HTML, были отклонены; предыдущий релиз восстанавливался там, где это применимо. Откат прежнего формата также прошёл.
- [Production workflow 48321091323](https://github.com/Officialsayp/zolotoy-dev-frontend/actions/runs/48321091323) успешно завершился после слияния PR владельцем. Обе задачи verify и nginx-profile и production-развёртывание прошли.
- Активный релиз: `027975ed39cc02976193cf765eb15277f41252b8-48321091323-1`. Предыдущий релиз: `bd6e1ce64b2e8f0650afc7304b838505843433c1-48274616301-1`. Журнал развёртывания сообщает, что все двенадцать Markdown-документов и llms.txt прошли дымовую проверку, а активация завершилась успешно в 14:21:41 UTC.
- Независимая SSH-проверка только для чтения подтвердила точный инвентарь сохранённого манифеста и SHA-256 всех 120 файлов, идентичность активного релиза и локальную дымовую HTTPS-проверку за 1,263 секунды. Дополнительная публичная HTTPS-проверка с VPS с обычным разрешением DNS и проверкой TLS прошла 26/26 проверок GET/HEAD для 13 машиночитаемых документов и публичной идентичности релиза. Это не независимый монитор доступности из разных географических точек.
- Намеренный сбой production или откат не выполнялись. Конфигурация хоста, DNS, TLS, привилегии и политика хранения не менялись. Выведенное из эксплуатации имя staging не запрашивалось.

[Инструкция production frontend](https://github.com/Officialsayp/zolotoy-dev-frontend/blob/027975ed39cc02976193cf765eb15277f41252b8/docs/deployment/SELECTEL_PRODUCTION.md) фиксирует обновлённый контракт дымовой проверки и отдельную политику хранения на хосте.

## Подтверждено по исходным репозиториям

**maxzolotoy.com — Officialsayp/maxzolotoy-com**:
`.github/workflows/deploy-direct-origin.yml` использует `/var/www/maxzolotoy/releases/<commit SHA>` с активным симлинком `/var/www/maxzolotoy/current`. Атомарная активация использует `/var/www/maxzolotoy/releases/.deploy-maxzolotoy.lock` и flock. Этап развёртывания внутри workflow не реализует широкую очистку старых релизов. Следующее ограничение относительно пути блокировки относится к историческому октябрьскому аудиту; приведённая выше декабрьская проверка подтверждает фактические пути блокировок. Существующий таймер очистки релизов VPS и его успешное выполнение подтверждены предоставленным владельцем выводом `systemctl` и `journalctl`. Его сервис сообщил `Deployment lock: ACQUIRED`; точный серверный путь блокировки и совместимость с развёртыванием требуют полной проверки скрипта и unit-файла перед изменениями.

**zolotoy.dev production — Officialsayp/zolotoy-dev-frontend**:
`scripts/selectel/production-remote.py` использует `/var/www/zolotoy-dev-production/releases/<SHA>-<run>-<attempt>/site`, `/var/www/zolotoy-dev-production/current` и блокировку `/var/www/zolotoy-dev-production/releases/.deploy-production.lock`. Включена явная транзакция отката с проверкой по манифесту. `docs/deployment/SELECTEL_PRODUCTION.md` исторически указывает, что старые релизы сохраняются и очистка релизов не выполняется до одобрения отдельной политики хранения. Это описание устарело относительно подтверждённого действующего таймера очистки VPS; согласуйте его перед изменением поведения.

**zolotoy.dev staging — Officialsayp/zolotoy-dev-frontend (исторические сведения)**:
`scripts/selectel/remote.sh` использует `/var/www/zolotoy-dev/releases/current`, блокировку `/var/www/zolotoy-dev/releases/.deploy.lock`, каталоги релизов, парные каталоги `.metadata-<release ID>` и, возможно, каталоги загрузки `.incoming-<release ID>`. `docs/deployment/SELECTEL_STAGING.md` описывает откат и сохранение старых и неуспешных кандидатов. Метаданные не становятся ненужными только потому, что их имя начинается с точки.

**Важно:** имена всех трёх файлов блокировки, пользователи, схемы именования релизов, расположение активных ссылок и семантика отката различаются. Не развёртывайте универсальную команду `find -mtime -delete` или одну общую глобальную службу очистки. Наличие файла блокировки не доказывает отсутствие выполняющегося развёртывания. Существующая очистка сообщает об успешном захвате блокировки для обоих production-сайтов, однако предоставленный усечённый вывод скрипта не позволил независимо установить полное совпадение путей блокировки с каждым CI workflow развёртывания. Не добавляйте, не изменяйте и не запускайте вручную очистку только на основании этого аудита.

## Инвентаризация оператором-владельцем — без удаления и запуска удалённых задач

Выполняйте непосредственно на существующем Selectel VPS в разрешённой SSH-сессии. Код читает только **метаданные верхнего уровня** трёх известных корней, не исследует содержимое релизов рекурсивно, не выводит идентификаторы релизов и не меняет `current`, файлы блокировки, каталоги релизов или таймеры.

~~~bash
(
  set -euo pipefail
  python3 -B - <<'PY'
import json
import os
import re
import stat
from pathlib import Path

layouts = {
    "maxzolotoy": (
        Path("/var/www/maxzolotoy"),
        "releases", "current", ".deploy-maxzolotoy.lock", "sha",
    ),
    "zolotoy_production": (
        Path("/var/www/zolotoy-dev-production"),
        "releases", "current", ".deploy-production.lock", "prod",
    ),
    "zolotoy_staging": (
        Path("/var/www/zolotoy-dev"),
        "releases", "releases/current", ".deploy.lock", "staging",
    ),
}
patterns = {
    "sha": re.compile(r"^[0-9a-f]{40}$"),
    "prod": re.compile(r"^(?:[0-9a-f]{40}-[0-9]+-[0-9]+|prod-[0-9]{8}T[0-9]{6}Z-[0-9a-f]+)$"),
    "staging": re.compile(r"^[0-9a-f]{40}-[0-9]+-[0-9]+$"),
}

def kind(path):
    try:
        mode = path.lstat().st_mode
    except (OSError, ValueError):
        return "missing-or-unreadable"
    if stat.S_ISLNK(mode):
        return "symlink"
    if stat.S_ISDIR(mode):
        return "directory"
    if stat.S_ISREG(mode):
        return "regular"
    return "other"

result = {}
for label, (base, release_name, current_name, lock_name, layout) in layouts.items():
    releases = base / release_name
    current = base / current_name
    lock = releases / lock_name
    inventory = {
        "release_root": kind(releases),
        "current": kind(current),
        "lock_file": kind(lock),
        "current_target_inside_release_root": False,
        "current_points_to_expected_layout": False,
        "top_level_release_directories": 0,
        "unrecognized_directories": 0,
        "metadata_directories": 0,
        "incoming_directories": 0,
        "other_entries": 0,
    }
    if inventory["release_root"] == "directory":
        if inventory["current"] == "symlink":
            try:
                resolved = current.resolve(strict=True)
                relative = resolved.relative_to(releases.resolve(strict=True))
                parts = relative.parts
                valid = (
                    len(parts) == 2 and parts[1] == "site"
                    if layout == "prod"
                    else len(parts) == 1
                )
                inventory["current_target_inside_release_root"] = True
                inventory["current_points_to_expected_layout"] = bool(
                    valid and patterns[layout].fullmatch(parts[0])
                    and kind(resolved) == "directory"
                )
            except (OSError, RuntimeError, ValueError):
                pass
        try:
            with os.scandir(releases) as entries:
                for item in entries:
                    name = item.name
                    if name in (lock_name, "current"):
                        continue
                    if item.is_dir(follow_symlinks=False):
                        if patterns[layout].fullmatch(name):
                            inventory["top_level_release_directories"] += 1
                        elif name.startswith(".metadata-") and layout == "staging":
                            inventory["metadata_directories"] += 1
                        elif name.startswith(".incoming-"):
                            inventory["incoming_directories"] += 1
                        else:
                            inventory["unrecognized_directories"] += 1
                    else:
                        inventory["other_entries"] += 1
        except OSError:
            inventory["listing_failed"] = True
    result[label] = inventory

print("=== RELEASE INVENTORY — NO DELETION ===")
print(json.dumps({
    "sites": result,
    "current_symlinks_changed": False,
    "lockfiles_modified": False,
    "releases_deleted": False,
    "automatic_cleanup_authorized": False,
}, indent=2, sort_keys=True))
PY
)
echo "Diagnostic exit code: $?"
echo "=== SSH SESSION STILL ACTIVE ==="
~~~

Количество каталогов релизов ничего не говорит об объёме занятого пространства: этот инструмент не рассчитывает размеры рекурсивно, чтобы избежать медленного сканирования production-контента. Проверка выполняется только для чтения и не захватывает блокировки развёртывания, поэтому наблюдение — снимок состояния в конкретный момент, потенциально подверженный гонке. Ранее архивированный старый релиз или действующий активный релиз **никогда** не следует удалять только потому, что число релизов превышает целевой показатель хранения.

## Наблюдавшееся хранение production-релизов и оставшиеся условия безопасности

Свидетельства владельца от 2026-10-31:
- Старый `maxzolotoy-release-cleanup.timer`: `disabled`; новый `site-releases-prune.timer`: `enabled`, следующий запланированный запуск 2026-11-01 около 04:20 UTC.
- Журнал успешного запуска `--apply` 2026-10-25: оба production-сайта сообщили `Deployment lock: ACQUIRED`, по одному защищённому релизу, `KEEP NEWEST: 5` и `MINIMUM AGE: 30 days`; сообщений `DELETE:` не появилось.
- Фрагмент скрипта также проверяет ID защищённых релизов, цели симлинков, возраст по времени изменения метаданных файловой системы и повторно проверяет `current` перед удалением.
- Количество на 2026-10-25: 10 каталогов релизов `maxzolotoy` и 6 `zolotoy.dev production`. Более поздняя инвентаризация только для чтения насчитала соответственно 17 и 9, с действительными указателями `current`. Staging имел один релиз, а также по одному каталогу `.incoming-*` и `.metadata-*` (оба с отметкой времени 2026-10-18); staging не охвачен наблюдавшимся журналом очистки двух сайтов.
- Успешный запуск `--apply` без удаления **не** является продемонстрированным безопасным удалением, репетицией отката или разрешением дополнительного удаления.

До изменения существующей очистки, её расширения на staging или одобрения дополнительных удалений подтвердите:
1. Фактический инвентарь сервера, активные симлинки и владение корневых каталогов.
2. Как минимум явно выбранный набор для отката каждого сайта, а не необоснованное универсальное число; защищайте активный релиз и любой релиз, на который ссылаются незавершённые текущие транзакции или одобренный тег отката.
3. Точную совместимость блокировок релизов *и захват блокировки* при очистке.
4. Соответствующие пары метаданных staging, политику для прерванных incoming-каталогов, манифесты целостности релизов и конкурентное исполнение развёртываний GitHub.
5. Доступность восстановления и тест отката для каждого сайта, отдельно одобренный dry-run планируемых удалений; затем отдельное разрешение до автоматического удаления.

Не путайте **локальное хранение релизов** с **хранением снимков S3** Restic. Restic forget/prune, даже при наличии политики хранения, изменяет общее удалённое хранилище и не входит в эту процедуру.

См. [эксплуатационный мониторинг production](current-vps-operational-check.ru.md), [условия приёмки переносимого восстановления](portable-vps-migration.ru.md) и [политику резервного копирования](../backups.ru.md).
