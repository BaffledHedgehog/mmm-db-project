"""Produce reviewable local hand-in files from actual PostgreSQL run outputs."""
import base64
import csv
import hashlib
import html
import json
import re
from pathlib import Path

import nbformat
from docx import Document
from docx.shared import Inches, Pt

ROOT = Path(__file__).parent
PROJ = ROOT / 'mmm_project'
RUN = json.loads((PROJ / 'results/run.json').read_text(encoding='utf-8'))
DICT = json.loads((PROJ / 'results/data_dictionary.json').read_text(encoding='utf-8'))

TITLES = [
    'Остатки материалов', 'Остатки готовой продукции', 'Заказы по моделям за 1 декабря',
    'План выпуска за 1–3 декабря', 'Динамика частичных отгрузок заказа 7001',
    'Аналитика процесса: невыполненная часть заказа 7001',
    'Дополнительно: закупка материалов для оставшегося плана',
]
REPORT_MAP = ['Рисунок 7 — отчёт об остатках сырья и материалов.',
              'Рисунок 5 — отчёт об остатках готовой продукции.',
              'Рисунок 4 — отчёт о заказах по моделям.',
              'Рисунок 6 — график работы сборочных линий.',
              'Реестр частичных отгрузок позиции заказа; данные исходного заказа соответствуют рисунку 3.',
              'Отдельный аналитический запрос для демонстрируемого процесса.',
              'Дополнительная иллюстрация перечня материалов и точки заказа.']
FINDINGS = [
    'Остатки после выдачи на линию 1: BAT — 26 шт., POL — 90 кг, WIRE — 188 м.',
    'На складе 5 изделий модели 001 и 3 модели 002. Модель 003 не имеет складских записей и выводится с остатком 0. Опытная модель 004 не входит в коммерческий каталог.',
    'За день заказано 16 единиц модели 001 и 4 единицы модели 002. Заказ 7003 от 2 декабря исключён.',
    'План модели 001: 25 изделий. Максимум за день — 10, он достигнут 1 и 3 декабря. План модели 002 — 8 изделий, максимум 2 декабря. Запись на 99 изделий от 4 декабря исключена.',
    'По первой позиции после партии 1001 отгружено 2, осталось 8; после партии 1002 — отгружено 5, осталось 5. По второй позиции отгрузок нет, осталось 4. Обе партии первой позиции относятся к 2 декабря.',
    'После операции остаются две невыполненные позиции и 9 изделий к отгрузке. До операции остаток был 12 изделий. Вторую позицию нельзя считать выполненной из-за наличия отгрузок по первой.',
    'На 2–3 декабря нужно 23 аккумулятора. После выдачи 1 декабря их 26; чтобы после выполнения плана сохранить точку заказа 10 шт., нужно купить 7 шт. Норма для моделей 001 и 002 — один аккумулятор на изделие.',
]

TABLE_DESCRIPTIONS = {
    'product_model': 'Каталог моделей; текстовый код сохраняет ведущие нули.',
    'retailer': 'Торговые предприятия и контакты из формы заказа.',
    'salesperson': 'Торговые представители и их территории.',
    'customer_order': 'Заголовок заказа, предприятие, дата регистрации и адрес доставки на момент заказа.',
    'order_item': 'Модель, количество и согласованная цена позиции заказа.',
    'assembly_line': 'Три сборочные линии компании.',
    'production_plan': 'Модель и плановый выпуск конкретной линии в конкретный день.',
    'material': 'Материалы, единицы измерения и точки заказа.',
    'bill_of_material': 'Расход материала на одно изделие модели; связь M:N с собственным атрибутом.',
    'material_movement': 'Неизменяемый журнал прихода и выдачи материалов; выдача связана с планом линии.',
    'vehicle_unit': 'Конкретное изделие: код модели, серийный номер, дата изготовления, признак прототипа.',
    'inventory_receipt': 'Приёмка серийного изделия на склад готовой продукции.',
    'shipment': 'Номер, дата и заказ одной отгрузки.',
    'shipment_unit': 'Серийные изделия партии с привязкой к позиции того же заказа и модели.',
    'registered_owner': 'Контактные данные покупателя из регистрационной карточки.',
    'primary_user': 'Основной пользователь изделия; ребёнок может участвовать в испытаниях до покупки.',
    'product_registration': 'Покупка и регистрация изделия, продавец, возраст пользователя на дату покупки и родство.',
    'survey_option': 'Варианты ответа об источнике информации и причинах покупки.',
    'registration_answer': 'Выбранные варианты анкеты; несколько ответов хранятся отдельными строками.',
    'fault_type': 'Единый классификатор неисправностей.',
    'service_center': 'Авторизованные сервисные центры.',
    'support_ticket': 'Обращение о конкретном изделии, контакты заявителя, вид неисправности и направление.',
    'test_type': 'Виды испытаний.',
    'product_test': 'Протокол испытания серийного или опытного изделия: время, место, участник и результат.',
}


def display(value):
    if value is None:
        return 'NULL'
    if isinstance(value, bool):
        return 'TRUE' if value else 'FALSE'
    if isinstance(value, str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}T00:00:00\.000Z', value):
        return value[:10]
    return str(value)


def markdown_table(rows):
    if not rows:
        return '(нет строк)'
    keys = list(rows[0])
    def safe(x):
        return display(x).replace('|', '\\|').replace('\n', '<br>')
    return '\n'.join(['| ' + ' | '.join(keys) + ' |', '| ' + ' | '.join(['---'] * len(keys)) + ' |'] +
                     ['| ' + ' | '.join(safe(row[k]) for k in keys) + ' |' for row in rows])


def html_table(rows):
    if not rows:
        return '<p>Нет строк.</p>'
    keys = list(rows[0])
    return '<table><thead><tr>' + ''.join('<th>' + html.escape(k) + '</th>' for k in keys) + \
        '</tr></thead><tbody>' + ''.join('<tr>' + ''.join('<td>' + html.escape(display(row[k])) + '</td>'
        for k in keys) + '</tr>' for row in rows) + '</tbody></table>'


def main():
    sections = []
    def text(title, body):
        sections.append((title, body, None, None))
    text('Статус локальной версии',
         'Работа подготовлена 7 декабря 2026 года по заданию преподавателя «Домашнее_задание_по_проектированию_БД_MMM.docx». '
         'Все приведённые результаты получены локально. На SQL College ничего не создано и не отправлено. '
         'Это подготовленный пакет для команды; серверные сведения и ссылки для сдачи заполняются после её регистрации.')
    text('Команда и реквизиты сдачи',
         'Участники и их фактические роли: пока не указаны. В задании требуется 2–5 человек. '
         'Предлагаемое распределение работ для обсуждения: анализ требований и концептуальная модель; '
         'логическая модель и ограничения; данные и запросы; проверка и демонстрация. '
         'Имя схемы на учебном сервере, версия серверного PostgreSQL, ссылки на совместные модели '
         'и видео: пока не заданы. Срок на странице курса: 20 декабря 2026 года, 23:59 МСК.')
    text('Требования и границы модели',
         'База объединяет приём заказов торговых предприятий, склад готовой продукции, частичные отгрузки, '
         'план по дням и линиям, состав моделей по материалам, выдачу материалов, регистрационные карточки, '
         'классифицированные обращения и протоколы испытаний. '
         'Модель изделия отделена от конкретного серийного экземпляра. Испытания привязаны к экземпляру, '
         'а не к покупке: опытный образец можно испытывать до продаж.')
    text('Исходные сведения и выбранные данные',
         'Из кейса взяты три сборочные линии, состав документов, возможность частичных отгрузок, '
         'необходимость серийного учёта, материальных норм, точек заказа и испытаний с роботами и детьми. '
         'Все имена, предприятия, контакты, товары, коды, цены, даты и количества в SQL — вымышленные учебные данные. '
         'Коды 001–004 относятся к придуманным моделям MMM Trail, Sprint, Rail и Future. '
         'Они не выданы за исправленную расшифровку каталога: расхождение 006/008/009 в исходном каталоге '
         'зафиксировано в ТЗ. Текстовый тип кода сохраняет ведущие нули. Цены заданы в условных денежных единицах.')
    text('Ключи и нормализация',
         'Каждый серийный экземпляр определяется парой (model_code, serial_no): одинаковый номер в разных моделях допустим. '
         'Позиция заказа имеет ключ (order_no, line_no), а пара (order_no, model_code) уникальна: одна модель '
         'хранится одной позицией заказа. Цена заказа отделена от текущей цены каталога. '
         'Нормы расхода имеют ключ (model_code, material_code), план линии — (plan_date, line_no). '
         'Связи M:N раскрыты таблицами bill_of_material и registration_answer. '
         'Данные справочников вынесены отдельно; составные FK в shipment_unit запрещают подмену модели или заказа. '
         'Адрес доставки и контакты заявителя — снимки фактов в момент операции, поэтому не зависят '
         'от последующей правки текущего адреса торгового предприятия или покупателя.')
    text('Допущения и обязательность связей',
         'Пустой заголовок заказа допустим как черновик; рабочие заказы в данных имеют позиции. '
         'На одной линии в один день планируется одна модель. Склад готовой продукции единственный; '
         'warehouse_location хранит место внутри него. Точки заказа выражены в единицах соответствующего материала. '
         'Возраст в карточке — возраст на дату покупки, а не вычисляемый текущий возраст. '
         'У экземпляра не более одной регистрационной карточки; история перепродаж не включена. '
         'Обращение возможно и до регистрации карточки, поэтому ссылается на изделие. '
         'У одного изделия может быть много обращений и испытаний. Робот не имеет child_id, '
         'детское испытание требует child_id. Возвраты, отмена проведённых отгрузок и изменение '
         'журнала материалов не входят в выбранный процесс. Для них потребуются отдельные корректирующие операции.')
    text('Две ER-диаграммы',
         'Концептуальная модель: conceptual.svg и conceptual.pdf. Подпись связи показывает '
         'кратность у начала и конца стрелки. Например, «1 → 0..N» означает: у дочерней '
         'сущности один родитель, у родительской от нуля до многих дочерних. '
         '«0..1 → 0..N» допускает отсутствие родителя у дочерней сущности. '
         'Связь модели с материалом M:N имеет атрибут нормы расхода. '
         'Логическая модель: logical.svg и logical.pdf. Показаны все таблицы, атрибуты, PK, '
         'обязательность полей NN и определения FK, в том числе составных. '
         'Открывайте векторные файлы в натуральном размере или с увеличением; они рассчитаны на большой лист. '
         'Ниже приведены обзорные изображения. DOT-файлы позволяют редактировать исходные модели локально. '
         'Совместные онлайн-ссылки и доступ преподавателя будут добавлены при публикации командой.')
    text('PostgreSQL и порядок воспроизведения',
         f"Локальная версия: {RUN['postgres_version']}. Среда PGlite 0.5.13 выполняет PostgreSQL, "
         'но доступ к учебному серверу и его версию этот прогон не проверяет. '
         'Локальная схема называется mmm_local. Скрипты запускаются в порядке 01_schema.sql, '
         '02_seed_before_demo.sql, 03_demo_second_shipment.sql. Команда из родительской папки: '
         'node run_mmm.mjs. Она каждый раз создаёт отдельную БД в памяти и записывает результаты в results/. '
         'Для обычного PostgreSQL сначала создайте отдельную пустую локальную схему mmm_local. '
         'Для учебного сервера используйте prepare_team.py с фактическим именем выданной общей схемы; '
         'генератор создаёт только локальные файлы и ничего не отправляет. Скрипты рассчитаны на чистую схему '
         'и не удаляют существующие объекты.')
    text('Учёт остатков и защита данных',
         'Остаток материала вычисляется как сумма движений, а готовых изделий — как число принятых '
         'серийных экземпляров без отгрузки. Счётчики, которые пришлось бы править отдельно, не хранятся. '
         'Одна отгрузка исполняется функцией ship_order_item в транзакции. Функция блокирует позицию заказа '
         'и выбирает доступные складские строки FOR UPDATE SKIP LOCKED. Заголовок и изделия проводятся '
         'вместе; при нехватке товара весь вызов откатывается. PK не позволяет отгрузить экземпляр дважды. '
         'Триггеры запрещают отрицательный текущий остаток материалов, превышение заказанного количества, '
         'уменьшение заказа ниже уже отгруженного и изменение проведённых складских фактов. '
         'Проверены последовательные успешные и ошибочные операции; многопользовательский нагрузочный '
         'тест в локальной среде не проводился. В реализации используется обычная изоляция READ COMMITTED.')
    text('Демонстрация: вторая частичная отгрузка',
         'Сотрудник склада обрабатывает заказ 7001 от предприятия «Игрушки Север». В первой позиции '
         'заказано 10 изделий модели 001, во второй — 4 изделия модели 002. До записи ролика отгрузка '
         '1001 от 2 декабря уже передала 2 изделия первой позиции. Остаток первой позиции — 8, '
         'второй — 4; на складе 8 изделий модели 001. '
         'Во время демонстрации выполняется 03_demo_second_shipment.sql: отгрузка 1002 той же датой '
         'передаёт ещё 3 серийных изделия. Теперь по первой позиции отгружено 5 и осталось 5, '
         'вторая всё ещё ожидает 4. Склад модели 001 уменьшился с 8 до 5. '
         'Итоговые данные после операции сохранены в results/final_data.json и воспроизводятся скриптами.')
    sections.append(('Состояние до операции',None,RUN['before']['fulfillment'],None))
    sections.append(('Состояние после операции',None,RUN['after']['fulfillment'],None))
    for i, (filename, record) in enumerate(RUN['queries'].items()):
        sections.append((f'{i+1}. {TITLES[i]}',REPORT_MAP[i] + ' ' + FINDINGS[i],record['rows'],record['query']))
    text('Проверка соответствия данным задания',
         'Материалы имеют три разные единицы измерения. В каталоге есть положительный и нулевой остаток. '
         'Модель 001 заказана дважды 1 декабря и ещё раз 2 декабря. План модели 001 распределён '
         'между двумя линиями 1 и 3 декабря, включает оба конца периода и меньший дневной план '
         '2 декабря; максимум достигнут дважды. Есть вторая модель и запись вне периода. '
         'У заказа 7001 две модели; по первой две недовыполняющие заказ партии в один день, '
         'по второй ни одной. Списание со склада связано с конкретными серийными изделиями. '
         'В дополнительном расчёте нормы расхода заданы явно и точка заказа учитывается после '
         'оставшегося плана. Неисправности классифицированы, а прототип 004 испытан без покупки.')
    text('Результат локальных проверок',
         f"Пройдены {RUN['passed']} проверки MMM: все шесть обязательных запросов, дополнительный расчёт "
         'закупки, атомарность операции и отката, ключи, согласованность модели и заказа, защита остатков, '
         'нулевой склад, границы периода, одинаковые максимумы, две партии в один день и пустая история '
         'второй позиции. Подробный журнал и контрольные суммы SQL находятся в results/run.json. '
         'CSV и JSON каждого результата лежат в results/. Отметки автопроверки SQL College не получены.')
    text('Что остаётся для сдачи',
         'Указать реальный состав команды и роли; зарегистрировать команду на странице «Командный проект»; '
         'создать общую схему в «Общих схемах PostgreSQL» и открыть доступ по почтам XLMS; '
         'сгенерировать скрипты с выданным именем схемы и выполнить их на сервере; '
         'повторить все шесть запросов там и заменить локальные результаты в записке серверными; '
         'опубликовать две модели в редакторе с доступом команды на редактирование и преподавателя на просмотр; '
         'записать видео по demo_script.txt, добавить ссылку и сдать пакет от команды. '
         'Эти действия не выполнены, поскольку пользователь поручил пока работать только локально, '
         'а состав команды и ссылка на видео ещё не заданы.')
    text('Источник',
         'Файл преподавателя «Домашнее_задание_по_проектированию_БД_MMM.docx», раздел «Задание» и рисунки 1–10. '
         'Библиографическая ссылка из файла: Jan L. Harrington, Relational Database Design and Implementation: '
         'Clearly Explained, 3rd ed., 2009, chapter 11, pp. 197–230, DOI 10.1016/B978-0-12-374730-3.00013-9. '
         'Сведения и требования извлечены из переданного документа; тексты результатов вычислены локально.')

    md=['# Mighty-Mite Motors: пояснительная записка\n']
    body=['<h1>Mighty-Mite Motors</h1><p class="lead">Проектирование базы данных · локальная версия от 7 декабря 2026</p>']
    doc=Document()
    for sec in doc.sections:
        sec.top_margin=Inches(.65);sec.bottom_margin=Inches(.65)
        sec.left_margin=Inches(.65);sec.right_margin=Inches(.65)
    normal=doc.styles['Normal'];normal.font.name='Arial';normal.font.size=Pt(10)
    doc.add_heading('Mighty-Mite Motors',0)
    doc.add_paragraph('Пояснительная записка. Локальная версия от 7 декабря 2026 года.')
    for title, paragraph, records, query in sections:
        md += ['\n## '+title+'\n']
        body.append('<h2>'+html.escape(title)+'</h2>')
        doc.add_heading(title,1)
        if paragraph:
            md.append(paragraph+'\n');body.append('<p>'+html.escape(paragraph)+'</p>');doc.add_paragraph(paragraph)
        if title=='Две ER-диаграммы':
            for kind,caption in [('conceptual','Концептуальная модель'),('logical','Логическая модель')]:
                md.append(f'![{caption}]({kind}.svg)\n\n[Векторная диаграмма PDF]({kind}.pdf)\n')
                body.append(f'<figure><a href="{kind}.svg" target="_blank"><img src="{kind}.svg" alt="{caption}"></a><figcaption>{caption}. <a href="{kind}.svg">SVG в натуральном размере</a> · <a href="{kind}.pdf">PDF</a></figcaption></figure>')
                png=PROJ/(kind+'.png')
                if png.exists():
                    doc.add_picture(str(png),width=Inches(6.7));doc.add_paragraph(caption+'; полный размер — '+kind+'.svg / '+kind+'.pdf')
        if query:
            md.append('```sql\n'+query+'```\n');body.append('<pre><code>'+html.escape(query)+'</code></pre>')
            p=doc.add_paragraph();run=p.add_run(query);run.font.name='Consolas';run.font.size=Pt(8)
        if records is not None:
            md.append(markdown_table(records)+'\n');body.append('<div class="table-scroll">'+html_table(records)+'</div>')
            if records:
                keys=list(records[0]);table=doc.add_table(rows=1,cols=len(keys));table.style='Light Shading Accent 1'
                for c,k in zip(table.rows[0].cells,keys):c.text=k
                for row in records:
                    for c,k in zip(table.add_row().cells,keys):c.text=display(row[k])
                for row in table.rows:
                    for cell in row.cells:
                        for p in cell.paragraphs:
                            for run in p.runs:run.font.size=Pt(8)
    md.append('\n## Словарь данных\n')
    body.append('<h2>Словарь данных</h2>')
    doc.add_heading('Словарь данных',1)
    for table, explanation in TABLE_DESCRIPTIONS.items():
        cols=[c for c in DICT['columns'] if c['table_name']==table]
        keys=[c['column_name'] for c in DICT['pk'] if c['table_name']==table]
        fks=[f['definition'] for f in DICT['fks'] if f['child'].split('.')[-1]==table]
        rows_out=[{'Поле':c['column_name'],'Тип':c['data_type'],'Обязательно':c['is_nullable']=='NO','PK':c['column_name'] in keys} for c in cols]
        md.extend([f'\n### {table}\n',explanation+'\n',markdown_table(rows_out)+'\n','\n'.join('`'+f+'`' for f in fks)+'\n'])
        body.append('<details><summary>'+table+' — '+html.escape(explanation)+'</summary>'+html_table(rows_out)+'<p>'+html.escape('; '.join(fks))+'</p></details>')
        doc.add_heading(table,2);doc.add_paragraph(explanation)
        doc.add_paragraph('PK: '+', '.join(keys)+'. FK: '+('; '.join(fks) if fks else 'нет')+'.')
        doc.add_paragraph('; '.join(c['column_name']+': '+c['data_type']+(' NOT NULL' if c['is_nullable']=='NO' else '') for c in cols))
    (PROJ/'report.md').write_text('\n'.join(md),encoding='utf-8')
    css='''body{font:16px/1.55 Arial,sans-serif;color:#14243a;max-width:1120px;margin:40px auto;padding:0 24px}h1{font-size:38px}h2{font-size:24px;margin-top:38px}h3{margin-top:24px}.lead{color:#52657e}pre{background:#f1f5f9;padding:16px;white-space:pre-wrap;overflow-wrap:anywhere;font-size:13px;border-radius:8px}table{border-collapse:collapse;font-size:13px;margin:12px 0;width:100%}td,th{border:1px solid #cbd5e1;padding:8px;text-align:left}th{background:#e2e8f0}img{max-width:100%;height:auto}.table-scroll{overflow:auto}figure{margin:20px 0}figcaption{font-size:14px;color:#52657e}details{margin:12px 0}summary{cursor:pointer;font-weight:bold}@media print{body{margin:0;font-size:10pt}h2{break-after:avoid}pre,table{font-size:8pt}figure{break-inside:avoid}details{display:none}a{color:inherit}}'''
    css=css.replace('details{display:none}','details{display:block;break-inside:avoid}table{break-inside:avoid}')
    (PROJ/'report.html').write_text('<!doctype html><html lang="ru"><meta charset="utf-8"><title>MMM — пояснительная записка</title><style>'+css+'</style><body>'+''.join(body)+'</body></html>',encoding='utf-8')
    doc.save(PROJ/'report.docx')

    # Keep XLMS's bootstrap, but label all saved query outputs as local PostgreSQL results.
    source=nbformat.read(ROOT/'sources/sqldb_an26_online_postgres_team.ipynb',as_version=4)
    bootstrap=source.cells[2].source
    nb=nbformat.v4.new_notebook(metadata={'local_execution_engine':RUN['postgres_version'],'remote_submitted':False})
    nb.cells=[nbformat.v4.new_markdown_cell('''# Mighty-Mite Motors — локальное решение

DDL, исходные данные, демонстрация и результаты запросов по заданию преподавателя.
Результаты ниже вычислены **локально** в PostgreSQL 18.6 через PGlite 0.5.13.
На сервере SQL College код не выполнялся. Перед запуском там нужно заменить `mmm_local`
фактическим именем общей схемы; генератор `prepare_team.py` создаёт такую копию локально.
Порядок: подключение, DDL, исходные данные, исходное состояние, вторая отгрузка, шесть запросов.
Для повторной записи видео используйте отдельную пустую схему и состояние до демонстрации:
повторная отгрузка с номером 1002 намеренно запрещена.
'''),nbformat.v4.new_code_cell(bootstrap)]
    for filename,title in [('01_schema.sql','Структура БД'),('02_seed_before_demo.sql','Данные до демонстрации')]:
        nb.cells.extend([nbformat.v4.new_markdown_cell('## '+title),nbformat.v4.new_code_cell('%%exec_sql connect=postgres\n'+(PROJ/filename).read_text(encoding='utf-8'))])
    nb.cells.append(nbformat.v4.new_markdown_cell('## До операции\n\n'+markdown_table(RUN['before']['fulfillment'])))
    nb.cells.append(nbformat.v4.new_code_cell('%%exec_sql connect=postgres\n'+(PROJ/'03_demo_second_shipment.sql').read_text(encoding='utf-8')))
    nb.cells.append(nbformat.v4.new_markdown_cell('## После операции\n\n'+markdown_table(RUN['after']['fulfillment'])))
    for i,(filename,record) in enumerate(RUN['queries'].items()):
        nb.cells.append(nbformat.v4.new_markdown_cell('## '+TITLES[i]+'\n\n'+FINDINGS[i]+'\n\nВывод из локального PostgreSQL:'))
        c=nbformat.v4.new_code_cell('%%sql_query connect=postgres\n'+record['query'])
        c.metadata['local_sql_execution']=True
        c.outputs=[nbformat.v4.new_output('display_data',data={'text/html':html_table(record['rows']),'text/plain':json.dumps(record['rows'],ensure_ascii=False,indent=2)},metadata={})]
        nb.cells.append(c)
    nb.cells.append(nbformat.v4.new_markdown_cell('## Подготовка к сдаче\n\n'+next(b for t,b,_,_ in sections if t=='Что остаётся для сдачи')))
    nbformat.validate(nb);nbformat.write(nb,PROJ/'project_MMM_local.ipynb')
    all_sql='-- LOCAL REPRODUCTION ONLY. Creates an isolated schema if absent.\nCREATE SCHEMA mmm_local;\n\n'+''.join((PROJ/f).read_text(encoding='utf-8')+'\n' for f in ['01_schema.sql','02_seed_before_demo.sql','03_demo_second_shipment.sql'])
    (PROJ/'all_in_one_local.sql').write_text(all_sql.rstrip()+'\n',encoding='utf-8',newline='\n')
    assignment=next((ROOT/'sources').glob('*MMM.docx'))
    (PROJ/'assignment_sha256.txt').write_text(hashlib.sha256(assignment.read_bytes()).hexdigest()+'  '+assignment.name+'\n',encoding='utf-8')
    print('Built MMM report (MD, HTML, DOCX), notebook, data dictionary and local SQL bundle.')


if __name__=='__main__':
    main()
