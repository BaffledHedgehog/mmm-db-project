"""Add unexecuted video cells without changing existing notebook cells."""
import copy
from pathlib import Path
import nbformat

ROOT=Path(__file__).parent
PROJ=ROOT/'mmm_project'
STATE_SQL='''SELECT i.model_code, i.quantity AS ordered_qty,
       COUNT(s.serial_no) AS shipped_qty,
       i.quantity - COUNT(s.serial_no) AS remaining_qty
FROM vaxge_0141.order_item i
LEFT JOIN vaxge_0141.shipment_vehicle s
    ON s.order_no = i.order_no AND s.model_code = i.model_code
WHERE i.order_no = 7001
GROUP BY i.model_code, i.quantity
ORDER BY i.model_code;'''

def add_video_cells(notebook):
    nb=nbformat.from_dict(copy.deepcopy(notebook))
    steps={c.get('metadata',{}).get('mmm_video_step') for c in nb['cells']}
    if {'reset','before','after'}<=steps:return nb
    if steps & {'reset','before','after'}:raise ValueError('Incomplete video cells already exist')
    demo=next(i for i,c in enumerate(nb['cells']) if c['cell_type']=='markdown' and ''.join(c['source']).strip()=='## Отгрузка\n\nЭтот блок уже выполнен.')
    assert nb['cells'][demo+1]['cell_type']=='code'
    assert 'INSERT INTO vaxge_0141.shipment VALUES (1002' in ''.join(nb['cells'][demo+1]['source'])
    def pair(step,title,text,magic,sql):
        heading=nbformat.v4.new_markdown_cell('## '+title+'\n\n'+text)
        code=nbformat.v4.new_code_cell(magic+'\n'+sql.rstrip())
        for cell,kind in [(heading,'heading'),(code,'code')]:
            cell['metadata']['mmm_video_step']=step
            cell['id']='mmm-video-'+step+'-'+kind
        return [heading,code]
    reset=pair('reset','Подготовка к видео',
        'Выполнить один раз до записи. Убираем вторую отгрузку и возвращаем три изделия на склад. После записи этот блок не запускать.',
        '%%exec_sql connect=postgres',(PROJ/'server_sql/04_prepare_video.sql').read_text(encoding='utf-8'))
    before=pair('before','До отгрузки',
        'Запустить на видео до блока "Отгрузка". Ожидается: 001 - заказано 10, отгружено 2, осталось 8; 002 - заказано 4, отгружено 0, осталось 4.',
        '%%sql_query connect=postgres',STATE_SQL)
    after=pair('after','После отгрузки',
        'Запустить после блока "Отгрузка". Ожидается: 001 - заказано 10, отгружено 5, осталось 5; 002 - заказано 4, отгружено 0, осталось 4. Затем выполнить "Что осталось отгрузить" и пять запросов из задания.',
        '%%sql_query connect=postgres',STATE_SQL)
    nb['cells'][demo:demo]=reset+before
    nb['cells'][demo+6:demo+6]=after
    nbformat.validate(nb)
    return nb

def main():
    for name in ['project_MMM_local.ipynb','project_MMM_server.ipynb']:
        path=PROJ/name
        nb=add_video_cells(nbformat.read(path,as_version=4))
        with path.open('w',encoding='utf-8',newline='\n') as handle:nbformat.write(nb,handle)
        print(name,len(nb['cells']),'cells')

if __name__=='__main__':main()
