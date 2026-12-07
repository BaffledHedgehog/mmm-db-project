# Mighty-Mite Motors: пояснительная записка


## Статус локальной версии

Работа подготовлена 7 декабря 2026 года по заданию преподавателя «Домашнее_задание_по_проектированию_БД_MMM.docx». Все приведённые результаты получены локально. На SQL College ничего не создано и не отправлено. Это подготовленный пакет для команды; серверные сведения и ссылки для сдачи заполняются после её регистрации.


## Команда и реквизиты сдачи

Участники и их фактические роли: пока не указаны. В задании требуется 2–5 человек. Предлагаемое распределение работ для обсуждения: анализ требований и концептуальная модель; логическая модель и ограничения; данные и запросы; проверка и демонстрация. Имя схемы на учебном сервере, версия серверного PostgreSQL, ссылки на совместные модели и видео: пока не заданы. Срок на странице курса: 20 декабря 2026 года, 23:59 МСК.


## Требования и границы модели

База объединяет приём заказов торговых предприятий, склад готовой продукции, частичные отгрузки, план по дням и линиям, состав моделей по материалам, выдачу материалов, регистрационные карточки, классифицированные обращения и протоколы испытаний. Модель изделия отделена от конкретного серийного экземпляра. Испытания привязаны к экземпляру, а не к покупке: опытный образец можно испытывать до продаж.


## Исходные сведения и выбранные данные

Из кейса взяты три сборочные линии, состав документов, возможность частичных отгрузок, необходимость серийного учёта, материальных норм, точек заказа и испытаний с роботами и детьми. Все имена, предприятия, контакты, товары, коды, цены, даты и количества в SQL — вымышленные учебные данные. Коды 001–004 относятся к придуманным моделям MMM Trail, Sprint, Rail и Future. Они не выданы за исправленную расшифровку каталога: расхождение 006/008/009 в исходном каталоге зафиксировано в ТЗ. Текстовый тип кода сохраняет ведущие нули. Цены заданы в условных денежных единицах.


## Ключи и нормализация

Каждый серийный экземпляр определяется парой (model_code, serial_no): одинаковый номер в разных моделях допустим. Позиция заказа имеет ключ (order_no, line_no), а пара (order_no, model_code) уникальна: одна модель хранится одной позицией заказа. Цена заказа отделена от текущей цены каталога. Нормы расхода имеют ключ (model_code, material_code), план линии — (plan_date, line_no). Связи M:N раскрыты таблицами bill_of_material и registration_answer. Данные справочников вынесены отдельно; составные FK в shipment_unit запрещают подмену модели или заказа. Адрес доставки и контакты заявителя — снимки фактов в момент операции, поэтому не зависят от последующей правки текущего адреса торгового предприятия или покупателя.


## Допущения и обязательность связей

Пустой заголовок заказа допустим как черновик; рабочие заказы в данных имеют позиции. На одной линии в один день планируется одна модель. Склад готовой продукции единственный; warehouse_location хранит место внутри него. Точки заказа выражены в единицах соответствующего материала. Возраст в карточке — возраст на дату покупки, а не вычисляемый текущий возраст. У экземпляра не более одной регистрационной карточки; история перепродаж не включена. Обращение возможно и до регистрации карточки, поэтому ссылается на изделие. У одного изделия может быть много обращений и испытаний. Робот не имеет child_id, детское испытание требует child_id. Возвраты, отмена проведённых отгрузок и изменение журнала материалов не входят в выбранный процесс. Для них потребуются отдельные корректирующие операции.


## Две ER-диаграммы

Концептуальная модель: conceptual.svg и conceptual.pdf. Подпись связи показывает кратность у начала и конца стрелки. Например, «1 → 0..N» означает: у дочерней сущности один родитель, у родительской от нуля до многих дочерних. «0..1 → 0..N» допускает отсутствие родителя у дочерней сущности. Связь модели с материалом M:N имеет атрибут нормы расхода. Логическая модель: logical.svg и logical.pdf. Показаны все таблицы, атрибуты, PK, обязательность полей NN и определения FK, в том числе составных. Открывайте векторные файлы в натуральном размере или с увеличением; они рассчитаны на большой лист. Ниже приведены обзорные изображения. DOT-файлы позволяют редактировать исходные модели локально. Совместные онлайн-ссылки и доступ преподавателя будут добавлены при публикации командой.

![Концептуальная модель](conceptual.svg)

[Векторная диаграмма PDF](conceptual.pdf)

![Логическая модель](logical.svg)

[Векторная диаграмма PDF](logical.pdf)


## PostgreSQL и порядок воспроизведения

Локальная версия: PostgreSQL 18.6 (PGlite 0.5.13) on wasm32-unknown-emscripten, compiled by emcc (Emscripten gcc/clang-like replacement + linker emulating GNU ld) 6.0.5 (1db513782be24469589d7cb8a1f1834e9a33f271), 32-bit. Среда PGlite 0.5.13 выполняет PostgreSQL, но доступ к учебному серверу и его версию этот прогон не проверяет. Локальная схема называется mmm_local. Скрипты запускаются в порядке 01_schema.sql, 02_seed_before_demo.sql, 03_demo_second_shipment.sql. Команда из родительской папки: node run_mmm.mjs. Она каждый раз создаёт отдельную БД в памяти и записывает результаты в results/. Для обычного PostgreSQL сначала создайте отдельную пустую локальную схему mmm_local. Для учебного сервера используйте prepare_team.py с фактическим именем выданной общей схемы; генератор создаёт только локальные файлы и ничего не отправляет. Скрипты рассчитаны на чистую схему и не удаляют существующие объекты.


## Учёт остатков и защита данных

Остаток материала вычисляется как сумма движений, а готовых изделий — как число принятых серийных экземпляров без отгрузки. Счётчики, которые пришлось бы править отдельно, не хранятся. Одна отгрузка исполняется функцией ship_order_item в транзакции. Функция блокирует позицию заказа и выбирает доступные складские строки FOR UPDATE SKIP LOCKED. Заголовок и изделия проводятся вместе; при нехватке товара весь вызов откатывается. PK не позволяет отгрузить экземпляр дважды. Триггеры запрещают отрицательный текущий остаток материалов, превышение заказанного количества, уменьшение заказа ниже уже отгруженного и изменение проведённых складских фактов. Проверены последовательные успешные и ошибочные операции; многопользовательский нагрузочный тест в локальной среде не проводился. В реализации используется обычная изоляция READ COMMITTED.


## Демонстрация: вторая частичная отгрузка

Сотрудник склада обрабатывает заказ 7001 от предприятия «Игрушки Север». В первой позиции заказано 10 изделий модели 001, во второй — 4 изделия модели 002. До записи ролика отгрузка 1001 от 2 декабря уже передала 2 изделия первой позиции. Остаток первой позиции — 8, второй — 4; на складе 8 изделий модели 001. Во время демонстрации выполняется 03_demo_second_shipment.sql: отгрузка 1002 той же датой передаёт ещё 3 серийных изделия. Теперь по первой позиции отгружено 5 и осталось 5, вторая всё ещё ожидает 4. Склад модели 001 уменьшился с 8 до 5. Итоговые данные после операции сохранены в results/final_data.json и воспроизводятся скриптами.


## Состояние до операции

| order_no | line_no | model_code | ordered_qty | shipped_qty | remaining_qty |
| --- | --- | --- | --- | --- | --- |
| 7001 | 1 | 001 | 10 | 2 | 8 |
| 7001 | 2 | 002 | 4 | 0 | 4 |


## Состояние после операции

| order_no | line_no | model_code | ordered_qty | shipped_qty | remaining_qty |
| --- | --- | --- | --- | --- | --- |
| 7001 | 1 | 001 | 10 | 5 | 5 |
| 7001 | 2 | 002 | 4 | 0 | 4 |


## 1. Остатки материалов

Рисунок 7 — отчёт об остатках сырья и материалов. Остатки после выдачи на линию 1: BAT — 26 шт., POL — 90 кг, WIRE — 188 м.

```sql
SELECT material_code, material_name, quantity_on_hand, unit
FROM mmm_local.material_stock
ORDER BY material_code;
```

| material_code | material_name | quantity_on_hand | unit |
| --- | --- | --- | --- |
| BAT | Аккумулятор | 26.000 | шт |
| POL | Полимер | 90.000 | кг |
| WIRE | Провод | 188.000 | м |


## 2. Остатки готовой продукции

Рисунок 5 — отчёт об остатках готовой продукции. На складе 5 изделий модели 001 и 3 модели 002. Модель 003 не имеет складских записей и выводится с остатком 0. Опытная модель 004 не входит в коммерческий каталог.

```sql
SELECT p.model_code,p.model_name,s.quantity_on_hand
FROM mmm_local.product_model p
JOIN mmm_local.finished_stock s USING(model_code)
WHERE p.catalog_flg
ORDER BY p.model_code;
```

| model_code | model_name | quantity_on_hand |
| --- | --- | --- |
| 001 | MMM Trail — вездеход | 5 |
| 002 | MMM Sprint — автомобиль | 3 |
| 003 | MMM Rail — поезд | 0 |


## 3. Заказы по моделям за 1 декабря

Рисунок 4 — отчёт о заказах по моделям. За день заказано 16 единиц модели 001 и 4 единицы модели 002. Заказ 7003 от 2 декабря исключён.

```sql
SELECT i.model_code,SUM(i.ordered_qty) AS ordered_qty
FROM mmm_local.customer_order o
JOIN mmm_local.order_item i USING(order_no)
WHERE o.registered_on=DATE '2026-12-01'
GROUP BY i.model_code
ORDER BY i.model_code;
```

| model_code | ordered_qty |
| --- | --- |
| 001 | 16 |
| 002 | 4 |


## 4. План выпуска за 1–3 декабря

Рисунок 6 — график работы сборочных линий. План модели 001: 25 изделий. Максимум за день — 10, он достигнут 1 и 3 декабря. План модели 002 — 8 изделий, максимум 2 декабря. Запись на 99 изделий от 4 декабря исключена.

```sql
WITH daily AS (
    SELECT model_code,plan_date,SUM(planned_qty) AS daily_qty
    FROM mmm_local.production_plan
    WHERE plan_date BETWEEN DATE '2026-12-01' AND DATE '2026-12-03'
    GROUP BY model_code,plan_date
), ranked AS (
    SELECT *,MAX(daily_qty) OVER(PARTITION BY model_code) AS max_daily_qty
    FROM daily
)
SELECT model_code,SUM(daily_qty) AS total_plan,MAX(max_daily_qty) AS max_daily_plan,
       string_agg(to_char(plan_date,'YYYY-MM-DD'),', ' ORDER BY plan_date)
           FILTER(WHERE daily_qty=max_daily_qty) AS peak_dates
FROM ranked
GROUP BY model_code
ORDER BY model_code;
```

| model_code | total_plan | max_daily_plan | peak_dates |
| --- | --- | --- | --- |
| 001 | 25 | 10 | 2026-12-01, 2026-12-03 |
| 002 | 8 | 8 | 2026-12-02 |


## 5. Динамика частичных отгрузок заказа 7001

Реестр частичных отгрузок позиции заказа; данные исходного заказа соответствуют рисунку 3. По первой позиции после партии 1001 отгружено 2, осталось 8; после партии 1002 — отгружено 5, осталось 5. По второй позиции отгрузок нет, осталось 4. Обе партии первой позиции относятся к 2 декабря.

```sql
WITH batches AS (
    SELECT order_no,line_no,shipment_no,COUNT(*)::integer AS batch_qty
    FROM mmm_local.shipment_unit
    GROUP BY order_no,line_no,shipment_no
), detail AS (
    SELECT i.order_no,i.line_no,i.model_code,i.ordered_qty,
           s.shipped_on,b.shipment_no,COALESCE(b.batch_qty,0) AS batch_qty
    FROM mmm_local.order_item i
    LEFT JOIN batches b USING(order_no,line_no)
    LEFT JOIN mmm_local.shipment s ON s.shipment_no=b.shipment_no
    WHERE i.order_no=7001
), progress AS (
    SELECT *,SUM(batch_qty) OVER (
        PARTITION BY order_no,line_no
        ORDER BY shipped_on,shipment_no
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS shipped_to_date
    FROM detail
)
SELECT order_no,line_no,model_code,ordered_qty,shipped_on,shipment_no,batch_qty,
       shipped_to_date,ordered_qty-shipped_to_date AS remaining_qty
FROM progress
ORDER BY line_no,shipped_on NULLS LAST,shipment_no NULLS LAST;
```

| order_no | line_no | model_code | ordered_qty | shipped_on | shipment_no | batch_qty | shipped_to_date | remaining_qty |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 7001 | 1 | 001 | 10 | 2026-12-02 | 1001 | 2 | 2 | 8 |
| 7001 | 1 | 001 | 10 | 2026-12-02 | 1002 | 3 | 5 | 5 |
| 7001 | 2 | 002 | 4 | NULL | NULL | 0 | 0 | 4 |


## 6. Аналитика процесса: невыполненная часть заказа 7001

Отдельный аналитический запрос для демонстрируемого процесса. После операции остаются две невыполненные позиции и 9 изделий к отгрузке. До операции остаток был 12 изделий. Вторую позицию нельзя считать выполненной из-за наличия отгрузок по первой.

```sql
-- How many order lines still await shipment, and how many units remain?
SELECT order_no,
       COUNT(*) FILTER(WHERE remaining_qty > 0) AS outstanding_lines,
       SUM(remaining_qty) AS outstanding_units
FROM mmm_local.order_fulfillment
WHERE order_no=7001
GROUP BY order_no;
```

| order_no | outstanding_lines | outstanding_units |
| --- | --- | --- |
| 7001 | 2 | 9 |


## 7. Дополнительно: закупка материалов для оставшегося плана

Дополнительная иллюстрация перечня материалов и точки заказа. На 2–3 декабря нужно 23 аккумулятора. После выдачи 1 декабря их 26; чтобы после выполнения плана сохранить точку заказа 10 шт., нужно купить 7 шт. Норма для моделей 001 и 002 — один аккумулятор на изделие.

```sql
-- Optional illustration. Remaining plan from Dec 2 to Dec 3, after the Dec 1 issue.
WITH need AS (
    SELECT b.material_code,SUM(p.planned_qty*b.qty_per_unit) AS required_qty
    FROM mmm_local.production_plan p
    JOIN mmm_local.bill_of_material b USING(model_code)
    WHERE p.plan_date BETWEEN DATE '2026-12-02' AND DATE '2026-12-03'
    GROUP BY b.material_code
)
SELECT s.material_code,s.unit,s.quantity_on_hand,
       COALESCE(n.required_qty,0) AS required_qty,s.reorder_point,
       GREATEST(COALESCE(n.required_qty,0)+s.reorder_point-s.quantity_on_hand,0) AS purchase_qty
FROM mmm_local.material_stock s LEFT JOIN need n USING(material_code)
ORDER BY s.material_code;
```

| material_code | unit | quantity_on_hand | required_qty | reorder_point | purchase_qty |
| --- | --- | --- | --- | --- | --- |
| BAT | шт | 26.000 | 23.000 | 10.000 | 7.000 |
| POL | кг | 90.000 | 53.500 | 20.000 | 0 |
| WIRE | м | 188.000 | 61.000 | 30.000 | 0 |


## Проверка соответствия данным задания

Материалы имеют три разные единицы измерения. В каталоге есть положительный и нулевой остаток. Модель 001 заказана дважды 1 декабря и ещё раз 2 декабря. План модели 001 распределён между двумя линиями 1 и 3 декабря, включает оба конца периода и меньший дневной план 2 декабря; максимум достигнут дважды. Есть вторая модель и запись вне периода. У заказа 7001 две модели; по первой две недовыполняющие заказ партии в один день, по второй ни одной. Списание со склада связано с конкретными серийными изделиями. В дополнительном расчёте нормы расхода заданы явно и точка заказа учитывается после оставшегося плана. Неисправности классифицированы, а прототип 004 испытан без покупки.


## Результат локальных проверок

Пройдены 34 проверки MMM: все шесть обязательных запросов, дополнительный расчёт закупки, атомарность операции и отката, ключи, согласованность модели и заказа, защита остатков, нулевой склад, границы периода, одинаковые максимумы, две партии в один день и пустая история второй позиции. Подробный журнал и контрольные суммы SQL находятся в results/run.json. CSV и JSON каждого результата лежат в results/. Отметки автопроверки SQL College не получены.


## Что остаётся для сдачи

Указать реальный состав команды и роли; зарегистрировать команду на странице «Командный проект»; создать общую схему в «Общих схемах PostgreSQL» и открыть доступ по почтам XLMS; сгенерировать скрипты с выданным именем схемы и выполнить их на сервере; повторить все шесть запросов там и заменить локальные результаты в записке серверными; опубликовать две модели в редакторе с доступом команды на редактирование и преподавателя на просмотр; записать видео по demo_script.txt, добавить ссылку и сдать пакет от команды. Эти действия не выполнены, поскольку пользователь поручил пока работать только локально, а состав команды и ссылка на видео ещё не заданы.


## Источник

Файл преподавателя «Домашнее_задание_по_проектированию_БД_MMM.docx», раздел «Задание» и рисунки 1–10. Библиографическая ссылка из файла: Jan L. Harrington, Relational Database Design and Implementation: Clearly Explained, 3rd ed., 2009, chapter 11, pp. 197–230, DOI 10.1016/B978-0-12-374730-3.00013-9. Сведения и требования извлечены из переданного документа; тексты результатов вычислены локально.


## Словарь данных


### product_model

Каталог моделей; текстовый код сохраняет ведущие нули.

| Поле | Тип | Обязательно | PK |
| --- | --- | --- | --- |
| model_code | text | TRUE | TRUE |
| model_name | text | TRUE | FALSE |
| catalog_price | numeric | TRUE | FALSE |
| catalog_flg | boolean | TRUE | FALSE |




### retailer

Торговые предприятия и контакты из формы заказа.

| Поле | Тип | Обязательно | PK |
| --- | --- | --- | --- |
| retailer_id | integer | TRUE | TRUE |
| retailer_name | text | TRUE | FALSE |
| street_address | text | TRUE | FALSE |
| city | text | TRUE | FALSE |
| state_code | text | FALSE | FALSE |
| postal_code | text | FALSE | FALSE |
| phone | text | TRUE | FALSE |
| fax | text | FALSE | FALSE |
| contact_first_name | text | TRUE | FALSE |
| contact_last_name | text | TRUE | FALSE |




### salesperson

Торговые представители и их территории.

| Поле | Тип | Обязательно | PK |
| --- | --- | --- | --- |
| salesperson_id | integer | TRUE | TRUE |
| full_name | text | TRUE | FALSE |
| territory | text | TRUE | FALSE |




### customer_order

Заголовок заказа, предприятие, дата регистрации и адрес доставки на момент заказа.

| Поле | Тип | Обязательно | PK |
| --- | --- | --- | --- |
| order_no | integer | TRUE | TRUE |
| retailer_id | integer | TRUE | FALSE |
| registered_on | date | TRUE | FALSE |
| salesperson_id | integer | FALSE | FALSE |
| source_kind | text | TRUE | FALSE |
| delivery_address | text | TRUE | FALSE |

`FOREIGN KEY (retailer_id) REFERENCES retailer(retailer_id)`
`FOREIGN KEY (salesperson_id) REFERENCES salesperson(salesperson_id)`


### order_item

Модель, количество и согласованная цена позиции заказа.

| Поле | Тип | Обязательно | PK |
| --- | --- | --- | --- |
| order_no | integer | TRUE | TRUE |
| line_no | integer | TRUE | TRUE |
| model_code | text | TRUE | FALSE |
| ordered_qty | integer | TRUE | FALSE |
| unit_price | numeric | TRUE | FALSE |

`FOREIGN KEY (order_no) REFERENCES customer_order(order_no)`
`FOREIGN KEY (model_code) REFERENCES product_model(model_code)`


### assembly_line

Три сборочные линии компании.

| Поле | Тип | Обязательно | PK |
| --- | --- | --- | --- |
| line_no | integer | TRUE | TRUE |
| line_name | text | TRUE | FALSE |




### production_plan

Модель и плановый выпуск конкретной линии в конкретный день.

| Поле | Тип | Обязательно | PK |
| --- | --- | --- | --- |
| plan_date | date | TRUE | TRUE |
| line_no | integer | TRUE | TRUE |
| model_code | text | TRUE | FALSE |
| planned_qty | integer | TRUE | FALSE |

`FOREIGN KEY (line_no) REFERENCES assembly_line(line_no)`
`FOREIGN KEY (model_code) REFERENCES product_model(model_code)`


### material

Материалы, единицы измерения и точки заказа.

| Поле | Тип | Обязательно | PK |
| --- | --- | --- | --- |
| material_code | text | TRUE | TRUE |
| material_name | text | TRUE | FALSE |
| unit | text | TRUE | FALSE |
| reorder_point | numeric | TRUE | FALSE |




### bill_of_material

Расход материала на одно изделие модели; связь M:N с собственным атрибутом.

| Поле | Тип | Обязательно | PK |
| --- | --- | --- | --- |
| model_code | text | TRUE | TRUE |
| material_code | text | TRUE | TRUE |
| qty_per_unit | numeric | TRUE | FALSE |

`FOREIGN KEY (material_code) REFERENCES material(material_code)`
`FOREIGN KEY (model_code) REFERENCES product_model(model_code)`


### material_movement

Неизменяемый журнал прихода и выдачи материалов; выдача связана с планом линии.

| Поле | Тип | Обязательно | PK |
| --- | --- | --- | --- |
| movement_id | integer | TRUE | TRUE |
| material_code | text | TRUE | FALSE |
| moved_on | date | TRUE | FALSE |
| signed_qty | numeric | TRUE | FALSE |
| reason | text | TRUE | FALSE |
| plan_date | date | FALSE | FALSE |
| line_no | integer | FALSE | FALSE |

`FOREIGN KEY (material_code) REFERENCES material(material_code)`
`FOREIGN KEY (plan_date, line_no) REFERENCES production_plan(plan_date, line_no)`


### vehicle_unit

Конкретное изделие: код модели, серийный номер, дата изготовления, признак прототипа.

| Поле | Тип | Обязательно | PK |
| --- | --- | --- | --- |
| model_code | text | TRUE | TRUE |
| serial_no | text | TRUE | TRUE |
| manufactured_on | date | TRUE | FALSE |
| prototype_flg | boolean | TRUE | FALSE |

`FOREIGN KEY (model_code) REFERENCES product_model(model_code)`


### inventory_receipt

Приёмка серийного изделия на склад готовой продукции.

| Поле | Тип | Обязательно | PK |
| --- | --- | --- | --- |
| model_code | text | TRUE | TRUE |
| serial_no | text | TRUE | TRUE |
| received_on | date | TRUE | FALSE |
| warehouse_location | text | TRUE | FALSE |

`FOREIGN KEY (model_code, serial_no) REFERENCES vehicle_unit(model_code, serial_no)`


### shipment

Номер, дата и заказ одной отгрузки.

| Поле | Тип | Обязательно | PK |
| --- | --- | --- | --- |
| shipment_no | integer | TRUE | TRUE |
| order_no | integer | TRUE | FALSE |
| shipped_on | date | TRUE | FALSE |

`FOREIGN KEY (order_no) REFERENCES customer_order(order_no)`


### shipment_unit

Серийные изделия партии с привязкой к позиции того же заказа и модели.

| Поле | Тип | Обязательно | PK |
| --- | --- | --- | --- |
| model_code | text | TRUE | TRUE |
| serial_no | text | TRUE | TRUE |
| shipment_no | integer | TRUE | FALSE |
| order_no | integer | TRUE | FALSE |
| line_no | integer | TRUE | FALSE |

`FOREIGN KEY (model_code, serial_no) REFERENCES inventory_receipt(model_code, serial_no)`
`FOREIGN KEY (order_no, line_no, model_code) REFERENCES order_item(order_no, line_no, model_code)`
`FOREIGN KEY (shipment_no, order_no) REFERENCES shipment(shipment_no, order_no)`


### registered_owner

Контактные данные покупателя из регистрационной карточки.

| Поле | Тип | Обязательно | PK |
| --- | --- | --- | --- |
| owner_id | integer | TRUE | TRUE |
| first_name | text | TRUE | FALSE |
| last_name | text | TRUE | FALSE |
| street_address | text | TRUE | FALSE |
| city | text | TRUE | FALSE |
| state_code | text | FALSE | FALSE |
| postal_code | text | FALSE | FALSE |
| phone | text | TRUE | FALSE |
| email | text | FALSE | FALSE |




### primary_user

Основной пользователь изделия; ребёнок может участвовать в испытаниях до покупки.

| Поле | Тип | Обязательно | PK |
| --- | --- | --- | --- |
| child_id | integer | TRUE | TRUE |
| child_name | text | FALSE | FALSE |
| birth_date | date | FALSE | FALSE |
| sex | text | TRUE | FALSE |




### product_registration

Покупка и регистрация изделия, продавец, возраст пользователя на дату покупки и родство.

| Поле | Тип | Обязательно | PK |
| --- | --- | --- | --- |
| model_code | text | TRUE | TRUE |
| serial_no | text | TRUE | TRUE |
| owner_id | integer | TRUE | FALSE |
| child_id | integer | TRUE | FALSE |
| retailer_id | integer | TRUE | FALSE |
| purchased_on | date | TRUE | FALSE |
| registered_on | date | TRUE | FALSE |
| primary_user_age | smallint | TRUE | FALSE |
| relationship | text | TRUE | FALSE |

`FOREIGN KEY (child_id) REFERENCES primary_user(child_id)`
`FOREIGN KEY (owner_id) REFERENCES registered_owner(owner_id)`
`FOREIGN KEY (retailer_id) REFERENCES retailer(retailer_id)`
`FOREIGN KEY (model_code, serial_no) REFERENCES vehicle_unit(model_code, serial_no)`


### survey_option

Варианты ответа об источнике информации и причинах покупки.

| Поле | Тип | Обязательно | PK |
| --- | --- | --- | --- |
| option_code | text | TRUE | TRUE |
| option_group | text | TRUE | FALSE |
| option_name | text | TRUE | FALSE |




### registration_answer

Выбранные варианты анкеты; несколько ответов хранятся отдельными строками.

| Поле | Тип | Обязательно | PK |
| --- | --- | --- | --- |
| model_code | text | TRUE | TRUE |
| serial_no | text | TRUE | TRUE |
| option_code | text | TRUE | TRUE |
| detail | text | FALSE | FALSE |

`FOREIGN KEY (model_code, serial_no) REFERENCES product_registration(model_code, serial_no)`
`FOREIGN KEY (option_code) REFERENCES survey_option(option_code)`


### fault_type

Единый классификатор неисправностей.

| Поле | Тип | Обязательно | PK |
| --- | --- | --- | --- |
| fault_code | text | TRUE | TRUE |
| fault_name | text | TRUE | FALSE |




### service_center

Авторизованные сервисные центры.

| Поле | Тип | Обязательно | PK |
| --- | --- | --- | --- |
| center_id | integer | TRUE | TRUE |
| center_name | text | TRUE | FALSE |
| address | text | TRUE | FALSE |
| phone | text | TRUE | FALSE |




### support_ticket

Обращение о конкретном изделии, контакты заявителя, вид неисправности и направление.

| Поле | Тип | Обязательно | PK |
| --- | --- | --- | --- |
| ticket_id | integer | TRUE | TRUE |
| model_code | text | TRUE | FALSE |
| serial_no | text | TRUE | FALSE |
| reported_at | timestamp with time zone | TRUE | FALSE |
| caller_first_name | text | TRUE | FALSE |
| caller_last_name | text | TRUE | FALSE |
| caller_phone | text | TRUE | FALSE |
| caller_address | text | TRUE | FALSE |
| fault_code | text | TRUE | FALSE |
| description | text | TRUE | FALSE |
| resolution_kind | text | TRUE | FALSE |
| center_id | integer | FALSE | FALSE |

`FOREIGN KEY (fault_code) REFERENCES fault_type(fault_code)`
`FOREIGN KEY (center_id) REFERENCES service_center(center_id)`
`FOREIGN KEY (model_code, serial_no) REFERENCES vehicle_unit(model_code, serial_no)`


### test_type

Виды испытаний.

| Поле | Тип | Обязательно | PK |
| --- | --- | --- | --- |
| test_type_code | text | TRUE | TRUE |
| test_type_name | text | TRUE | FALSE |




### product_test

Протокол испытания серийного или опытного изделия: время, место, участник и результат.

| Поле | Тип | Обязательно | PK |
| --- | --- | --- | --- |
| test_id | integer | TRUE | TRUE |
| model_code | text | TRUE | FALSE |
| serial_no | text | TRUE | FALSE |
| performed_at | timestamp with time zone | TRUE | FALSE |
| location | text | TRUE | FALSE |
| test_type_code | text | TRUE | FALSE |
| description | text | TRUE | FALSE |
| result | text | TRUE | FALSE |
| tester_kind | text | TRUE | FALSE |
| child_id | integer | FALSE | FALSE |

`FOREIGN KEY (child_id) REFERENCES primary_user(child_id)`
`FOREIGN KEY (test_type_code) REFERENCES test_type(test_type_code)`
`FOREIGN KEY (model_code, serial_no) REFERENCES vehicle_unit(model_code, serial_no)`
