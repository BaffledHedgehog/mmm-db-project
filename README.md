# Mighty-Mite Motors — проект по базам данных

Отдельный проект по заданию преподавателя о производстве и продаже детских автомобилей MMM.
Реализованы продажи, план выпуска, материалы, серийный склад и частичные отгрузки,
регистрационные карточки, обращения покупателей и испытания опытных образцов.

**24 таблицы, две ER-диаграммы, 6 обязательных запросов и 34 пройденные локальные проверки.**
Проверки выполняются в PostgreSQL 18.6 через PGlite 0.5.13. На учебный сервер проект пока не загружен.

## Основные файлы

| Материал | Файл |
| --- | --- |
| ТЗ преподавателя | [DOCX](sources/Домашнее_задание_по_проектированию_БД_MMM.docx), [извлечённый текст](sources/project_assignment.txt) |
| Пояснительная записка | [Markdown](mmm_project/report.md), [DOCX](mmm_project/report.docx), [PDF](mmm_project/report.pdf), [HTML](mmm_project/report.html) |
| Концептуальная модель | [SVG](mmm_project/conceptual.svg), [PDF](mmm_project/conceptual.pdf), [исходник DOT](mmm_project/conceptual.dot) |
| Логическая модель | [SVG](mmm_project/logical.svg), [PDF](mmm_project/logical.pdf), [исходник DOT](mmm_project/logical.dot) |
| Рабочий ноутбук | [project_MMM_local.ipynb](mmm_project/project_MMM_local.ipynb) |
| Сценарий демонстрации | [demo_script.txt](mmm_project/demo_script.txt) |
| Проверки и результаты | [Журнал](mmm_project/results/run.json), [словарь данных](mmm_project/results/data_dictionary.json), [итоговые данные](mmm_project/results/final_data.json) |

HTML и SVG можно скачать и открыть локально; GitHub показывает исходный HTML как текст.
Все контакты и операции в учебных данных вымышлены.

## Быстрый локальный запуск

Нужны Node.js 22 или новее. Отдельная установка PostgreSQL для тестового прогона не требуется.

```powershell
npm ci
npm test
```

Каждый прогон создаёт отдельную БД в памяти, выполняет DDL и загрузку данных,
показывает вторую частичную отгрузку и проверяет результаты запросов и ограничения.
Результаты записываются в `mmm_project/results/`. Скрипт не подключается к SQL College.

В обычном локальном PostgreSQL можно выполнить [all_in_one_local.sql](mmm_project/all_in_one_local.sql)
в отдельной БД, где ещё нет схемы `mmm_local`. Скрипт создаёт эту схему и не удаляет существующие объекты.

## Порядок SQL и запросы

1. [01_schema.sql](mmm_project/01_schema.sql) — таблицы, ограничения, представления и функция отгрузки.
2. [02_seed_before_demo.sql](mmm_project/02_seed_before_demo.sql) — данные и первая партия заказа 7001.
3. [03_demo_second_shipment.sql](mmm_project/03_demo_second_shipment.sql) — вторая партия, которую показываем во время видео.

| Запрос | Назначение |
| --- | --- |
| [q01](mmm_project/q01_material_stock.sql) | Остатки материалов |
| [q02](mmm_project/q02_finished_stock.sql) | Склад всех моделей каталога, включая нулевой остаток |
| [q03](mmm_project/q03_daily_orders.sql) | Заказы по моделям за 1 декабря |
| [q04](mmm_project/q04_production_plan.sql) | План за 1–3 декабря, дневной максимум и все даты максимума |
| [q05](mmm_project/q05_partial_shipments.sql) | Нарастающий итог двух партий и позиция без отгрузок |
| [q06](mmm_project/q06_process_analytics.sql) | Аналитика операции: сколько позиций и единиц ещё не отгружено |
| [q07, дополнительный](mmm_project/q07_material_purchase_optional.sql) | Закупка материалов с учётом плана и точки заказа |

Итог демонстрации: по первой позиции заказа 7001 отгружено 5 из 10 изделий, по второй — 0 из 4.
На складе модели 001 осталось 5 изделий. Партии 1001 и 1002 проведены в один день.

## Пересборка записки

```powershell
python -m pip install -r requirements.txt
python -m playwright install chromium
npm test
python build_mmm_report.py
python render_report.py
python build_mmm_report.py
```

Последний запуск добавляет изображения диаграмм в DOCX. Векторные PDF диаграмм рассчитаны
на большой лист; для чтения всех полей используйте увеличение.

## Подготовка к сдаче

По ТЗ требуется команда из **2–5 человек**. На странице курса срок сдачи — **20 декабря 2026 года, 23:59 МСК**.

- Зарегистрировать команду в [«Командном проекте»](https://sql.college/lab/xlms/project_activity?course_launch=dbsql_an_onl_26_fall&material_id=cu_sql_team_project_01).
- Создать [общую схему PostgreSQL](https://sql.college/lab/xlms/shared_schemas?course_launch=dbsql_an_onl_26_fall), добавить участников по почтам XLMS.
- Подставить выданное сервисом имя схемы: `python prepare_team.py --schema имя_схемы`.
  Генератор запишет только локальные копии в `for_server/`; ничего не отправит на сервер.
- Выполнить 01 и 02 в пустой общей схеме. Выполнить 03 во время записи видео и сохранить итоговые данные.
- Повторить все шесть обязательных запросов на сервере и обновить записку серверными результатами и версией PostgreSQL.
- Указать фактический состав команды и роли, совместные ссылки на модели и ссылку на видео.
  Участникам нужен доступ к редактированию моделей, преподавателю — к просмотру моделей и видео.

GitHub хранит проект и позволяет работать с DOT-файлами совместно. Требуемые ТЗ ссылки на онлайн-редактор
и видеоролик ещё предстоит оформить. Доступ к репозиторию сам по себе не даёт доступа к схеме SQL College.
