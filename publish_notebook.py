"""Save the completed project workbook with revision checks and local backups."""
import argparse
import json
from pathlib import Path
from urllib.parse import quote
import nbformat
from deploy_sqlcollege import College, ROOT, PROJ, BASE, COURSE, store

def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=['prepare','publish']);p.add_argument('--cookie',required=True)
    args=p.parse_args();client=College(args.cookie,'vaxge_0141')
    r=client.session.get(BASE+'/lab/xlms/student/portal/courses/'+COURSE,timeout=30);r.raise_for_status()
    material=next(m for m in r.json()['materials'] if m['id']=='sqldb_an26_online_postgres_team')
    names=[material['file'],material['file'].replace('.ipynb','_ind.ipynb')]
    if args.action=='prepare':
        path=COURSE+'/'+names[0]
        r=client.session.get(BASE+'/lab/api/files/'+quote(path),timeout=30);r.raise_for_status()
        model=r.json();store(ROOT/'.private/project_workbook_before.json',model)
        nb=model['content']
        bootstrap=next(c for c in nb['cells'] if c['cell_type']=='code')['source']
        (ROOT/'sources/sqlcollege_bootstrap.py').write_text(''.join(bootstrap),encoding='utf-8',newline='\n')
        folder=PROJ/'server_sql';folder.mkdir(exist_ok=True)
        for file in list(PROJ.glob('q*.sql'))+[PROJ/x for x in ['01_schema.sql','02_seed_before_demo.sql','03_demo_second_shipment.sql']]:
            (folder/file.name).write_text(client.text(file.name),encoding='utf-8',newline='\n')
        print('Saved current bootstrap and schema-qualified SQL.')
        return
    nb=json.loads((PROJ/'project_MMM_server.ipynb').read_text(encoding='utf-8'))
    paths=[]
    for name in names+['MMM_AVY_team.ipynb','project_MMM_server.ipynb']:
        path=COURSE+'/'+name;url=BASE+'/lab/api/files/'+quote(path)
        r=client.session.get(url,timeout=30)
        headers={}
        if r.ok:
            model=r.json();store(ROOT/'.private'/('backup_'+name+'.json'),model)
            etag=r.headers.get('ETag')
            if not etag:raise RuntimeError('No revision token for existing workbook')
            headers['If-Match']=etag
        elif r.status_code==404:
            model={'name':name,'path':path,'type':'notebook','format':'json'};headers['If-None-Match']='*'
        else:r.raise_for_status()
        model['content']=nb
        result=client.session.put(url,headers=headers,json=model,timeout=60)
        if not result.ok:raise RuntimeError(f'Workbook save failed ({result.status_code}): '+result.text[:300])
        check=client.session.get(url,timeout=30);check.raise_for_status()
        assert check.json()['content']['cells']==nb['cells']
        paths.append(path)
        print('Saved and read back:',name)
    store(PROJ/'server_results/notebook_receipt.json',{'paths':paths,'cell_count':len(nb['cells'])})

if __name__=='__main__':main()
