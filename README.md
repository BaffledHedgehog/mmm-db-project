# Mighty-Mite Motors

Проект AVY-team по базам данных.

Арсений Колесников, Владимир Беляев, Ярослав Ляхов, Степан Суворов.
Работали вместе, вклад каждого примерно 25%.

## Готовые файлы

- [Записка](mmm_project/report.md), [DOCX](mmm_project/report.docx), [PDF](mmm_project/report.pdf).
- [Ноутбук с серверными результатами](mmm_project/project_MMM_server.ipynb).
- [Концептуальная модель](mmm_project/conceptual.pdf), [логическая модель](mmm_project/logical.pdf).
- Редактируемые схемы: [conceptual.drawio](mmm_project/conceptual.drawio), [logical.drawio](mmm_project/logical.drawio). Открываются в diagrams.net.
- В Drive с редактированием по ссылке: [концептуальная](https://drive.google.com/file/d/1BLXPeQ3cZV-63glLFvp4vhaE8OPu4_NN/view), [логическая](https://drive.google.com/file/d/1HRNScFMIRUWvYJiggFqtt7T2Zq4NQaw3/view). Выбрать "Открыть с помощью draw.io".
- [ТЗ преподавателя](sources/Домашнее_задание_по_проектированию_БД_MMM.docx).
- [Сценарий видео](mmm_project/demo_script.txt).

## Учебный сервер

База `db_training`, PostgreSQL 16.15, общая схема `vaxge_0141`.
У всех четырех участников есть доступ к схеме.
На сервере 17 таблиц, данные и две частичные отгрузки заказа 7001.

SQL с полными именами таблиц лежит в [server_sql](mmm_project/server_sql/).
Сохраненные результаты шести запросов лежат в [server_results](mmm_project/server_results/).

В заказе 7001 первая позиция отгружена на 5 из 10 изделий, вторая на 0 из 4.
Складской остаток модели 001 равен 5.

## SQL

1. `01_schema.sql`: таблицы и ограничения.
2. `02_seed_before_demo.sql`: данные и первая отгрузка.
3. `03_demo_second_shipment.sql`: вторая отгрузка.
4. `q01`-`q05`: пять запросов из задания.
5. `q06`: отдельный запрос по процессу отгрузки.

Использованы темы лонгридов: CREATE TABLE, PK, FK, CHECK, INSERT, UPDATE,
JOIN, GROUP BY, CTE, SUM и MAX OVER. Функций и триггеров нет.

## Локальная проверка

Нужен Node.js 22 или новее:

```powershell
npm.cmd ci
node run_mmm.mjs
```

Проверка создает отдельную БД в памяти. На учебный сервер она не обращается.
Проходят 14 проверок данных, запросов и ограничений.

Проверка кодировки, документов и архивов:

```powershell
python -m pip install -r requirements.txt
python check_encoding.py
```

Описание GitHub хранится в `repository.json`. Его сохраняем через `python github_metadata.py --fix`.

Для пересборки записки:

```powershell
python -m pip install -r requirements.txt
python -m playwright install chromium
python build_mmm_report.py
python render_report.py
python build_mmm_report.py
```

## Что осталось

Записать видео по сценарию, добавить ссылку в `team.json` и пересобрать записку.
Владимиру и Степану нужно войти в AVY-team на SQL College: доступ к схеме уже выдан,
но в списке команды пока только два участника.
После проверки файлов сдать один комплект через страницу командного проекта.

Пароли и куки в репозитории не хранятся. Файл ТЗ сохранен в исходном виде.
