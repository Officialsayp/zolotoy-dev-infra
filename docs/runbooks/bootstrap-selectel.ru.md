# Runbook — начальная настройка backend-хоста Selectel

[English](bootstrap-selectel.md) · **Русский**

> Перевод исходного документа; даты, технические значения и границы доказательств сохранены.

Статус: **запланировано / не выполнялось для `zolotoy.dev`**.

Применяйте только после появления хотя бы одного реального backend image и readiness contract.

Для восстановления **существующего хоста статических сайтов**, а не нового backend, используйте отдельные [защищённый Ansible web VPS baseline](web-vps-bootstrap.md) и [portable VPS recovery runbook](portable-vps-migration.md). Bootstrap сайтов **не** устанавливает Docker и не реализует этот backend-план.

## Предварительные условия

- Выбраны проект Selectel, регион и размер сервера.
- Подготовлен SSH key.
- Подтверждено владение DNS.
- Зафиксирован выбор container registry.
- Есть хотя бы один backend image.
- Измерены требования сервиса к ресурсам, достаточные для выбора первого VPS.
- В Git нет production secrets.

Selectel предоставляет стандартные cloud servers и образ Containers Ready с Docker, Docker Compose и Portainer. Документированный минимум Containers Ready: 2 vCPU, 2 GB RAM, 20 GB boot disk; это минимум продукта, не автоматически правильный размер для Kafka + четырёх сервисов.

## Общая процедура

1. Создать VPS с доступом по SSH key.
2. Применить firewall/security-group: SSH от предполагаемых административных источников, публичный HTTP/HTTPS, без публичных портов DB/Redis/Kafka.
3. Установить/проверить Docker Engine + Compose либо использовать выбранный готовый образ.
4. Создать отдельный deployment directory и непривилегированного оператора, где практично.
5. Аутентифицироваться в выбранном registry без коммита credentials.
6. Установить первую проверенную Compose/edge config из этого repo только после выяснения, какой web server уже обслуживает VPS; не заменять активный listener сайта по умолчанию.
7. Проверить config до запуска.
8. Запустить внутренние службы, затем приложение, затем edge.
9. Проверить readiness локально на хосте.
10. Только потом публиковать DNS сервиса.
11. Проверить HTTPS и внешний smoke request.
12. Записать реальные server/runtime details в эксплуатационный inventory без секретов.

## Не копировать maxzolotoy.com вслепую

Runbook saypix — полезная модель recovery/rollback, но IP, domain records, static release layout и меры по сохранности mail DNS принадлежат другому сайту. Переносите дисциплину процесса, не project-specific values.
