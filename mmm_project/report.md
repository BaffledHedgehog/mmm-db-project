# Проект Mighty-Mite Motors


## Команда

AVY-team. Работали вместе, вклад каждого примерно 20%.

| Участник | Основная часть |
| --- | --- |
| Арсений Колесников | Модель данных и ограничения |
| Владимир Беляев | Данные и запросы по остаткам |
| Ярослав Ляхов | Отгрузка и запросы по заказам |
| Степан Суворов | Записка и сценарий видео |
| Нияз Баширов | Проверка запросов и ограничений |


## База данных

Схема: vaxge_0141. База: db_training. Версия: PostgreSQL 16.15. Все результаты ниже получены на sql.college 14 декабря 2026 года. В ноутбуке сначала запускаем ячейку подключения. Каждый SELECT ниже запускаем в отдельной ячейке Code со строкой %%sql_query connect=postgres в начале. Имена таблиц уже включают схему.


## Что храним

У MMM есть модели продукции, материалы, заказы магазинов и отгрузки. Для каждой модели храним нормы расхода материалов. План выпуска задаем по дням и линиям. Каждое готовое изделие учитываем по коду модели и серийному номеру. Отдельно храним регистрацию покупки, обращения о поломках и испытания. Испытанию не нужна запись о покупке, поэтому можно проверить опытный образец до продаж.


## Данные и допущения

Из кейса взяли процессы компании и три сборочные линии. Модели, коды, цены, даты и контакты выбрали сами. Это учебные данные. Коды 001-004 не копируют спорные номера из каталога. Одну модель записываем в заказе одной позицией. Цену продажи храним в позиции заказа, отдельно от цены каталога. Возраст ребенка сохраняем на дату покупки. Для каждого материала используем одну единицу измерения.


## Таблицы и ключи

Всего 17 таблиц. У позиции заказа ключ (order_no, model_code), у изделия ключ (model_code, serial_no). Таблица shipment_vehicle связывает отгрузку с серийными изделиями и позицией заказа. Ее ключ не дает отгрузить одно изделие дважды. Составные внешние ключи проверяют, что партия относится к нужному заказу и модели. Остатки меняем обычным UPDATE. Перед отгрузкой проверяем наличие и заказанное количество.


## Модели данных

В концептуальной модели показаны сущности и связи. Подпись 1 : 0..N означает одного родителя и любое число дочерних записей. В логической модели указаны поля, PK, FK и обязательность полей NN.

![Концептуальная модель](conceptual.svg)

[Открыть в Drive](https://drive.google.com/file/d/1BLXPeQ3cZV-63glLFvp4vhaE8OPu4_NN/view?usp=drivesdk)

![Логическая модель](logical.svg)

[Открыть в Drive](https://drive.google.com/file/d/1HRNScFMIRUWvYJiggFqtt7T2Zq4NQaw3/view?usp=drivesdk)


## Нормы и остатки материалов

Для модели 001 нужен 1 аккумулятор, 2.5 кг полимера и 3 м провода. Выдача материалов на 4 изделия записана в material_issue. После нее остатки уменьшены с 30 до 26 аккумуляторов, со 100 до 90 кг полимера и с 200 до 188 м провода. Нормы выбраны для учебного примера. Точки заказа хранятся в material. План и нормы позволяют посчитать будущий расход.


## Операция отгрузки

Процесс: частичная отгрузка заказа. Сотрудник склада проверяет остатки и оформляет следующую партию. В заказе 7001 есть 10 изделий модели 001 и 4 изделия модели 002. До демонстрации по первой модели отгружено 2 изделия. Отправляем еще 3, записываем партию 1002 и меняем in_stock у этих изделий на false. Остаток первой позиции уменьшается с 8 до 5, складской остаток тоже с 8 до 5. Вторую модель пока не отгружаем.


## До операции

| model_code | ordered_qty | shipped_qty | remaining_qty |
| --- | --- | --- | --- |
| 001 | 10 | 2 | 8 |
| 002 | 4 | 0 | 4 |


## SQL операции

```sql
-- По позиции осталось 8 изделий, на складе есть 8. Отгружаем еще 3.
INSERT INTO vaxge_0141.shipment VALUES (1002,7001,DATE '2026-12-02');
INSERT INTO vaxge_0141.shipment_vehicle VALUES
('001','TR-0003',1002,7001),('001','TR-0004',1002,7001),('001','TR-0005',1002,7001);
UPDATE vaxge_0141.vehicle SET in_stock = false
WHERE model_code = '001' AND serial_no IN ('TR-0003','TR-0004','TR-0005');
```


## После операции

| model_code | ordered_qty | shipped_qty | remaining_qty |
| --- | --- | --- | --- |
| 001 | 10 | 5 | 5 |
| 002 | 4 | 0 | 4 |


## Запрос 1. Остатки материалов

Отчет по рисунку 7 из задания. На складе 26 аккумуляторов, 90 кг полимера и 188 м провода.

```sql
SELECT material_code, material_name, stock_qty, unit
FROM vaxge_0141.material
ORDER BY material_code;
```

| material_code | material_name | stock_qty | unit |
| --- | --- | --- | --- |
| BAT | Аккумулятор | 26.0 | шт |
| POL | Полимер | 90.0 | кг |
| WIRE | Провод | 188.0 | м |


## Запрос 2. Остатки готовой продукции

Отчет по рисунку 5 из задания. Модель 003 тоже попала в результат, хотя ее нет на складе.

```sql
SELECT m.model_code, m.model_name, COUNT(v.serial_no) AS stock_qty
FROM vaxge_0141.product_model m
LEFT JOIN vaxge_0141.vehicle v
    ON v.model_code = m.model_code AND v.in_stock = true
WHERE m.in_catalog = true
GROUP BY m.model_code, m.model_name
ORDER BY m.model_code;
```

| model_code | model_name | stock_qty |
| --- | --- | --- |
| 001 | Вездеход | 5 |
| 002 | Автомобиль | 3 |
| 003 | Поезд | 0 |


## Запрос 3. Заказы по моделям

Отчет по рисунку 4 из задания. За 1 декабря заказали 16 изделий модели 001 и 4 изделия модели 002. Заказ от 2 декабря не учитываем.

```sql
SELECT i.model_code,SUM(i.quantity) AS ordered_qty
FROM vaxge_0141.customer_order o
JOIN vaxge_0141.order_item i USING(order_no)
WHERE o.registered_on=DATE '2026-12-01'
GROUP BY i.model_code
ORDER BY i.model_code;
```

| model_code | ordered_qty |
| --- | --- |
| 001 | 16 |
| 002 | 4 |


## Запрос 4. План выпуска

Отчет по рисунку 6 из задания. Сначала суммируем выпуск по всем линиям за день. У модели 001 план за период равен 25. Дневной максимум 10 достигнут 1 и 3 декабря. Поэтому для нее две строки. Границы периода включены.

```sql
WITH daily AS (
    SELECT model_code, plan_date, SUM(planned_qty) AS daily_qty
    FROM vaxge_0141.production_plan
    WHERE plan_date BETWEEN DATE '2026-12-01' AND DATE '2026-12-03'
    GROUP BY model_code, plan_date
), totals AS (
    SELECT model_code, plan_date, daily_qty,
           SUM(daily_qty) OVER (PARTITION BY model_code) AS total_plan,
           MAX(daily_qty) OVER (PARTITION BY model_code) AS max_daily_plan
    FROM daily
)
SELECT model_code, total_plan, max_daily_plan, plan_date AS peak_date
FROM totals
WHERE daily_qty = max_daily_plan
ORDER BY model_code, peak_date;
```

| model_code | total_plan | max_daily_plan | peak_date |
| --- | --- | --- | --- |
| 001 | 25 | 10 | 2026-12-01 |
| 001 | 25 | 10 | 2026-12-03 |
| 002 | 8 | 8 | 2026-12-02 |


## Запрос 5. Частичные отгрузки

По модели 001 сначала отгрузили 2 изделия, потом еще 3. Осталось 5. По модели 002 отгрузок нет, осталось 4. Обе партии отправлены 2 декабря, поэтому внутри даты сортируем по номеру отгрузки.

```sql
WITH batches AS (
    SELECT order_no, model_code, shipment_no, COUNT(*) AS batch_qty
    FROM vaxge_0141.shipment_vehicle
    GROUP BY order_no, model_code, shipment_no
), detail AS (
    SELECT i.order_no, i.model_code, i.quantity AS ordered_qty,
           s.shipped_on, b.shipment_no, COALESCE(b.batch_qty,0) AS batch_qty
    FROM vaxge_0141.order_item i
    LEFT JOIN batches b ON b.order_no = i.order_no AND b.model_code = i.model_code
    LEFT JOIN vaxge_0141.shipment s ON s.shipment_no = b.shipment_no
    WHERE i.order_no = 7001
), progress AS (
    SELECT *, SUM(batch_qty) OVER (
        PARTITION BY order_no, model_code
        ORDER BY shipped_on, shipment_no
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS shipped_to_date
    FROM detail
)
SELECT order_no, model_code, ordered_qty, shipped_on, shipment_no,
       batch_qty, shipped_to_date, ordered_qty - shipped_to_date AS remaining_qty
FROM progress
ORDER BY model_code, shipped_on, shipment_no;
```

| order_no | model_code | ordered_qty | shipped_on | shipment_no | batch_qty | shipped_to_date | remaining_qty |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 7001 | 001 | 10 | 2026-12-02 | 1001 | 2 | 2 | 8 |
| 7001 | 001 | 10 | 2026-12-02 | 1002 | 3 | 5 | 5 |
| 7001 | 002 | 4 | NULL | NULL | 0 | 0 | 4 |


## Запрос 6. Что осталось отгрузить

Вопрос: сколько позиций и изделий заказа 7001 еще не отгружено? После операции осталось 2 позиции и 9 изделий. До нее оставалось 12 изделий.

```sql
WITH balance AS (
    SELECT i.order_no, i.model_code, i.quantity - COUNT(s.serial_no) AS remaining_qty
    FROM vaxge_0141.order_item i
    LEFT JOIN vaxge_0141.shipment_vehicle s
        ON s.order_no = i.order_no AND s.model_code = i.model_code
    WHERE i.order_no = 7001
    GROUP BY i.order_no, i.model_code, i.quantity
)
SELECT order_no, COUNT(*) AS outstanding_lines, SUM(remaining_qty) AS outstanding_units
FROM balance
WHERE remaining_qty > 0
GROUP BY order_no;
```

| order_no | outstanding_lines | outstanding_units |
| --- | --- | --- |
| 7001 | 2 | 9 |


## Видео

https://disk.yandex.ru/i/aM_gp-i2z1uP1g


## Источник

Задание преподавателя: Домашнее_задание_по_проектированию_БД_MMM.docx. Основа кейса: Jan L. Harrington, Relational Database Design and Implementation, 3-е издание, 2009, глава 11.
