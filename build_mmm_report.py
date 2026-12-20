"""Build the report and notebook from the saved server results."""
import html
import json
import re
from pathlib import Path
import nbformat
from prepare_video_notebook import add_video_cells
from docx import Document
from docx.shared import Inches, Pt

ROOT=Path(__file__).parent
PROJ=ROOT/'mmm_project'
TEAM=json.loads((ROOT/'team.json').read_text(encoding='utf-8'))
RUN=json.loads((PROJ/'server_results/run.json').read_text(encoding='utf-8'))
TITLES=['Остатки материалов','Остатки готовой продукции','Заказы по моделям','План выпуска','Частичные отгрузки','Что осталось отгрузить']
EXPLANATIONS=[
 'Отчет по рисунку 7 из задания. На складе 26 аккумуляторов, 90 кг полимера и 188 м провода.',
 'Отчет по рисунку 5 из задания. Модель 003 тоже попала в результат, хотя ее нет на складе.',
 'Отчет по рисунку 4 из задания. За 1 декабря заказали 16 изделий модели 001 и 4 изделия модели 002. Заказ от 2 декабря не учитываем.',
 'Отчет по рисунку 6 из задания. Сначала суммируем выпуск по всем линиям за день. У модели 001 план за период равен 25. Дневной максимум 10 достигнут 1 и 3 декабря. Поэтому для нее две строки. Границы периода включены.',
 'По модели 001 сначала отгрузили 2 изделия, потом еще 3. Осталось 5. По модели 002 отгрузок нет, осталось 4. Обе партии отправлены 2 декабря, поэтому внутри даты сортируем по номеру отгрузки.',
 'Вопрос: сколько позиций и изделий заказа 7001 еще не отгружено? После операции осталось 2 позиции и 9 изделий. До нее оставалось 12 изделий.'
]

def value(v):
    if v is None:return 'NULL'
    if isinstance(v,bool):return 'true' if v else 'false'
    if isinstance(v,str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}T00:00:00\.000Z',v):return v[:10]
    return str(v)

def table_md(rows):
    if not rows:return 'Нет строк.'
    keys=list(rows[0]);return '\n'.join(['| '+' | '.join(keys)+' |','| '+' | '.join(['---']*len(keys))+' |']+['| '+' | '.join(value(r[k]).replace('|','/') for k in keys)+' |' for r in rows])

def table_html(rows):
    if not rows:return '<p>Нет строк.</p>'
    keys=list(rows[0]);return '<table><tr>'+''.join('<th>'+html.escape(k)+'</th>' for k in keys)+'</tr>'+''.join('<tr>'+''.join('<td>'+html.escape(value(r[k]))+'</td>' for k in keys)+'</tr>' for r in rows)+'</table>'

def main():
    sections=[]
    def add(title,text='',rows=None,sql=None):sections.append((title,text,rows,sql))
    add('Команда','AVY-team. '+TEAM['contribution'],[{'Участник':m['name'],'Основная часть':m['work']} for m in TEAM['members']])
    add('База данных',f"Схема: {RUN['schema']}. База: {RUN['database_name']}. Версия: PostgreSQL 16.15. Все результаты ниже получены на sql.college 14 декабря 2026 года. В ноутбуке сначала запускаем ячейку подключения. Каждый SELECT ниже запускаем в отдельной ячейке Code со строкой %%sql_query connect=postgres в начале. Имена таблиц уже включают схему.")
    add('Что храним','У MMM есть модели продукции, материалы, заказы магазинов и отгрузки. Для каждой модели храним нормы расхода материалов. План выпуска задаем по дням и линиям. Каждое готовое изделие учитываем по коду модели и серийному номеру. Отдельно храним регистрацию покупки, обращения о поломках и испытания. Испытанию не нужна запись о покупке, поэтому можно проверить опытный образец до продаж.')
    add('Данные и допущения','Из кейса взяли процессы компании и три сборочные линии. Модели, коды, цены, даты и контакты выбрали сами. Это учебные данные. Коды 001-004 не копируют спорные номера из каталога. Одну модель записываем в заказе одной позицией. Цену продажи храним в позиции заказа, отдельно от цены каталога. Возраст ребенка сохраняем на дату покупки. Для каждого материала используем одну единицу измерения.')
    add('Таблицы и ключи','Всего 17 таблиц. У позиции заказа ключ (order_no, model_code), у изделия ключ (model_code, serial_no). Таблица shipment_vehicle связывает отгрузку с серийными изделиями и позицией заказа. Ее ключ не дает отгрузить одно изделие дважды. Составные внешние ключи проверяют, что партия относится к нужному заказу и модели. Остатки меняем обычным UPDATE. Перед отгрузкой проверяем наличие и заказанное количество.')
    add('Модели данных','В концептуальной модели показаны сущности и связи. Подпись 1 : 0..N означает одного родителя и любое число дочерних записей. В логической модели указаны поля, PK, FK и обязательность полей NN.')
    add('Нормы и остатки материалов','Для модели 001 нужен 1 аккумулятор, 2.5 кг полимера и 3 м провода. Выдача материалов на 4 изделия записана в material_issue. После нее остатки уменьшены с 30 до 26 аккумуляторов, со 100 до 90 кг полимера и с 200 до 188 м провода. Нормы выбраны для учебного примера. Точки заказа хранятся в material. План и нормы позволяют посчитать будущий расход.')
    add('Операция отгрузки','Процесс: частичная отгрузка заказа. Сотрудник склада проверяет остатки и оформляет следующую партию. В заказе 7001 есть 10 изделий модели 001 и 4 изделия модели 002. До демонстрации по первой модели отгружено 2 изделия. Отправляем еще 3, записываем партию 1002 и меняем in_stock у этих изделий на false. Остаток первой позиции уменьшается с 8 до 5, складской остаток тоже с 8 до 5. Вторую модель пока не отгружаем.')
    add('До операции',rows=RUN['before']['fulfillment'])
    add('SQL операции',sql=RUN.get('demo_sql',(PROJ/'03_demo_second_shipment.sql').read_text(encoding='utf-8').replace('mmm_local',RUN['schema'])))
    add('После операции',rows=RUN['after']['fulfillment'])
    for i,record in enumerate(RUN['queries'].values()):add(f'Запрос {i+1}. {TITLES[i]}',EXPLANATIONS[i],record['rows'],record['query'])
    add('Видео',TEAM.get('video_url') or 'Ссылка будет добавлена после записи командного видео.')
    add('Источник','Задание преподавателя: Домашнее_задание_по_проектированию_БД_MMM.docx. Основа кейса: Jan L. Harrington, Relational Database Design and Implementation, 3-е издание, 2009, глава 11.')
    doc=Document();doc.styles['Normal'].font.name='Arial';doc.styles['Normal'].font.size=Pt(10)
    for s in doc.sections:s.top_margin=Inches(.6);s.bottom_margin=Inches(.6);s.left_margin=Inches(.6);s.right_margin=Inches(.6)
    doc.add_heading('Проект Mighty-Mite Motors',0)
    md=['# Проект Mighty-Mite Motors\n'];body=['<h1>Проект Mighty-Mite Motors</h1>']
    for title,text,rows,sql in sections:
        md.append('\n## '+title+'\n');body.append('<h2>'+html.escape(title)+'</h2>');doc.add_heading(title,1)
        if text:
            md.append(text+'\n')
            content=html.escape(text)
            if title=='Видео' and text.startswith('https://'):
                content='<a href="'+html.escape(text,quote=True)+'">'+content+'</a>'
            body.append('<p>'+content+'</p>')
            doc.add_paragraph(text)
        if title=='Модели данных':
            for kind,label in [('conceptual','Концептуальная модель'),('logical','Логическая модель')]:
                link=TEAM.get('diagrams',{}).get(kind,{}).get('url')
                md.append(f'![{label}]({kind}.svg)\n\n'+(f'[Открыть в Drive]({link})\n' if link else ''))
                body.append(f'<figure><img src="{kind}.svg"><figcaption>{label}</figcaption></figure>')
                if link:body.append('<p><a href="'+html.escape(link)+'">'+label+' в Drive</a></p>');doc.add_paragraph(label+': '+link)
                if (PROJ/(kind+'.png')).exists():doc.add_picture(str(PROJ/(kind+'.png')),width=Inches(6.7))
                doc.add_paragraph('Полная диаграмма: '+kind+'.pdf. Редактируемый файл: '+kind+'.drawio.')
        if sql:
            md.append('```sql\n'+sql.rstrip()+'\n```\n');body.append('<pre>'+html.escape(sql)+'</pre>')
            p=doc.add_paragraph();r=p.add_run(sql);r.font.name='Consolas';r.font.size=Pt(8)
        if rows is not None:
            md.append(table_md(rows)+'\n');body.append(table_html(rows))
            if rows:
                keys=list(rows[0]);t=doc.add_table(rows=1,cols=len(keys));t.style='Light Shading Accent 1'
                for c,k in zip(t.rows[0].cells,keys):c.text=k
                for row in rows:
                    for c,k in zip(t.add_row().cells,keys):c.text=value(row[k])
                for rr in t.rows:
                    for cc in rr.cells:
                        for p in cc.paragraphs:
                            for r in p.runs:r.font.size=Pt(8)
    (PROJ/'report.md').write_text('\n'.join(md),encoding='utf-8',newline='\n')
    css='body{font:15px/1.5 Arial;max-width:1100px;margin:32px auto;color:#172033}h2{margin-top:30px}pre{font:12px/1.4 Consolas;background:#f3f5f7;padding:12px;white-space:pre-wrap}table{border-collapse:collapse;font-size:12px;width:100%}td,th{border:1px solid #bbb;padding:6px;text-align:left}img{max-width:100%}figure{margin:12px 0}@media print{body{margin:0;font-size:10pt}pre{font-size:8pt}table{font-size:8pt;break-inside:avoid}h2{break-after:avoid}}'
    (PROJ/'report.html').write_text('<!doctype html><html lang="ru"><meta charset="utf-8"><title>MMM</title><style>'+css+'</style><body>'+''.join(body)+'</body></html>',encoding='utf-8',newline='\n')
    doc.save(PROJ/'report.docx')
    bootstrap=(ROOT/'sources/sqlcollege_bootstrap.py').read_text(encoding='utf-8') if (ROOT/'sources/sqlcollege_bootstrap.py').exists() else nbformat.read(ROOT/'sources/sqldb_an26_online_postgres_team.ipynb',as_version=4).cells[2].source
    nb=nbformat.v4.new_notebook(metadata={'sqlcollege_schema':RUN['schema'],'results_source':'SQL College PostgreSQL 16.15'})
    nb.cells=[nbformat.v4.new_markdown_cell('# MMM, AVY-team\n\nСхема `'+RUN['schema']+'`. Таблицы и данные уже загружены. Для просмотра результатов запускаем ячейки SELECT. DDL и INSERT повторно не запускаем.'),nbformat.v4.new_code_cell(bootstrap)]
    nb.cells[0].source += '\n\n' + ', '.join(m['name'] for m in TEAM['members'])
    nb.cells[0].source += '\n\n' + TEAM['contribution']
    if TEAM.get('video_url'):
        nb.cells[0].source += '\n\n[Видео проекта]('+TEAM['video_url']+')'
    for kind,label in [('conceptual','Концептуальная модель'),('logical','Логическая модель')]:
        link=TEAM.get('diagrams',{}).get(kind,{}).get('url')
        if link:nb.cells[0].source += '\n\n['+label+']('+link+')'
    for filename,label in [('01_schema.sql','Таблицы'),('02_seed_before_demo.sql','Исходные данные'),('03_demo_second_shipment.sql','Отгрузка')]:
        server_file=PROJ/'server_sql'/filename
        sql=server_file.read_text(encoding='utf-8') if server_file.exists() else (PROJ/filename).read_text(encoding='utf-8').replace('mmm_local',RUN['schema'])
        nb.cells.extend([nbformat.v4.new_markdown_cell('## '+label+'\n\nЭтот блок уже выполнен.'),nbformat.v4.new_code_cell('%%exec_sql connect=postgres\n'+sql)])
    for i,record in enumerate(RUN['queries'].values()):
        nb.cells.append(nbformat.v4.new_markdown_cell('## '+TITLES[i]+'\n\n'+EXPLANATIONS[i]))
        c=nbformat.v4.new_code_cell('%%sql_query connect=postgres\n'+record['query'])
        c.outputs=[nbformat.v4.new_output('display_data',data={'text/html':table_html(record['rows']),'text/plain':table_md(record['rows'])})];nb.cells.append(c)
    nb=add_video_cells(nb)
    nbformat.validate(nb)
    for name in ['project_MMM_local.ipynb','project_MMM_server.ipynb']:
        with (PROJ/name).open('w',encoding='utf-8',newline='\n') as handle:nbformat.write(nb,handle)
    combined='CREATE SCHEMA mmm_local;\n'+''.join((PROJ/f).read_text(encoding='utf-8') for f in ['01_schema.sql','02_seed_before_demo.sql','03_demo_second_shipment.sql'])
    (PROJ/'all_in_one_local.sql').write_text(combined.rstrip()+'\n',encoding='utf-8',newline='\n')
    print('Built report and server notebook: 17 tables, 6 queries.')

if __name__=='__main__':main()
