"""Deploy the MMM project to an explicitly named shared SQL College schema.

Authentication stays in memory; no cookies or API tokens are saved in the repo.
DDL and seed are separate atomic server calls. Existing objects are never dropped.
"""
import argparse
import csv
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import requests

ROOT = Path(__file__).parent
PROJ = ROOT / 'mmm_project'
COURSE = 'dbsql_an_onl_26_fall'
BASE = 'https://sql.college'


class College:
    def __init__(self, cookie_path, schema):
        if not re.fullmatch(r'[a-z_][a-z0-9_]{0,62}', schema):
            raise ValueError('Invalid shared-schema identifier')
        self.schema = schema
        self.session = requests.Session()
        for item in json.loads(Path(cookie_path).read_text(encoding='utf-8')):
            self.session.cookies.set(item['name'], item['value'], domain=item['domain'], path=item.get('path', '/'))
        response = self.session.get(BASE + '/lab/api/session', timeout=30)
        response.raise_for_status()
        auth = response.json()
        self.email = auth['email']
        self.backend = BASE + auth['backend_url']
        self.session.headers['Authorization'] = 'Bearer ' + auth['api_token']

    def sql(self, query, *, execute=False):
        response = self.session.post(self.backend + 'lite/sql/' + ('exec' if execute else 'run'),
            json={'course_launch': COURSE, 'connection': 'postgres', 'query': query, 'limit': 1000}, timeout=145)
        if not response.ok:
            raise RuntimeError(f'SQL College HTTP {response.status_code}: {response.text[:4000]}')
        result = response.json()
        if not execute:
            if result.get('truncated'):
                raise RuntimeError('Query result was truncated; use a bounded query')
            return [dict(zip(result['columns'], row)) for row in result['rows']]
        return result

    def text(self, filename):
        sql = (PROJ / filename).read_text(encoding='utf-8')
        # The HTTP SQL service owns the transaction and prohibits session SET.
        # Use full table names instead.
        sql = re.sub(r'(?m)^SET search_path TO mmm_local, public;\s*', '', sql)
        sql = re.sub(r'(?m)^\s*(BEGIN|COMMIT);\s*$', '', sql)
        sql = sql.replace('mmm_local', self.schema)
        ddl = (PROJ / '01_schema.sql').read_text(encoding='utf-8')
        names = re.findall(r'CREATE TABLE\s+(\w+)', ddl)
        pattern = re.compile(r'(?<![\w.])(' + '|'.join(sorted(names, key=len, reverse=True)) + r')(?![\w])')
        chunks = re.split(r"('(?:''|[^'])*'|--[^\n]*|/\*.*?\*/)", sql, flags=re.S)
        for i in range(0, len(chunks), 2):
            chunks[i] = pattern.sub(lambda m: self.schema + '.' + m[1], chunks[i])
        return ''.join(chunks)


def store(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8', newline='\n')


def snapshot(client):
    schema = client.schema
    balance = f'''SELECT i.model_code,i.quantity AS ordered_qty,
        COUNT(s.serial_no) AS shipped_qty,i.quantity-COUNT(s.serial_no) AS remaining_qty
        FROM {schema}.order_item i LEFT JOIN {schema}.shipment_vehicle s
        ON s.order_no=i.order_no AND s.model_code=i.model_code
        WHERE i.order_no=7001 GROUP BY i.model_code,i.quantity ORDER BY i.model_code'''
    return {'stock': client.sql(client.text('q02_finished_stock.sql')),
            'fulfillment': client.sql(balance),
            'analytics': client.sql(client.text('q06_process_analytics.sql'))}


def bootstrap(client, output):
    objects = client.sql("SELECT table_name FROM information_schema.tables WHERE table_schema='" + client.schema + "'")
    if objects:
        raise RuntimeError('Shared schema is not empty. Refusing to overwrite existing objects.')
    receipt = {'schema': client.schema, 'account': client.email, 'stages': []}
    for filename in ['01_schema.sql', '02_seed_before_demo.sql']:
        sql = client.text(filename)
        result = client.sql(sql, execute=True)
        receipt['stages'].append({'file': filename, 'sql_sha256': hashlib.sha256(sql.encode()).hexdigest(),
                                  'result': result, 'completed_at': datetime.now(timezone.utc).isoformat()})
        store(output / 'deployment.json', receipt)
        print('Completed on SQL College:', filename, flush=True)
    before = snapshot(client)
    assert before['fulfillment'][0]['shipped_qty'] == 2
    assert before['fulfillment'][0]['remaining_qty'] == 8
    store(output / 'before_demo.json', before)
    print('Initial state verified: first batch 2, order line balance 8.', flush=True)


def collect(client, output):
    metadata = client.sql('SELECT version() AS version,current_database() AS database_name,current_user AS user_name')[0]
    queries = {}
    for path in sorted(PROJ.glob('q*.sql')):
        sql = client.text(path.name)
        rows = client.sql(sql)
        queries[path.name] = {'query': sql, 'rows': rows}
        store(output / path.with_suffix('.json').name, rows)
        with (output / path.with_suffix('.csv').name).open('w', encoding='utf-8-sig', newline='') as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]) if rows else [])
            writer.writeheader(); writer.writerows(rows)
        print('Server query:', path.name, len(rows), 'rows', flush=True)
    after = snapshot(client)
    expected = [['001', 5, 5], ['002', 0, 4]]
    actual = [[r['model_code'], r['shipped_qty'], r['remaining_qty']] for r in after['fulfillment']]
    assert actual == expected, actual
    assert [(r['model_code'], int(r['stock_qty'])) for r in queries['q02_finished_stock.sql']['rows']] == [('001', 5), ('002', 3), ('003', 0)]
    assert [(r['model_code'], int(r['total_plan']), int(r['max_daily_plan']), r['peak_date']) for r in queries['q04_production_plan.sql']['rows']] == [('001', 25, 10, '2026-12-01'), ('001', 25, 10, '2026-12-03'), ('002', 8, 8, '2026-12-02')]
    report = {'date': '2026-12-14', 'engine': 'SQL College PostgreSQL', 'postgres_version': metadata['version'],
              'database_name': metadata['database_name'], 'user_name': metadata['user_name'], 'schema': client.schema,
              'remote_execution': True, 'before': json.loads((output / 'before_demo.json').read_text(encoding='utf-8')),
              'after': after, 'queries': queries, 'checked_at': datetime.now(timezone.utc).isoformat()}
    report['demo_sql'] = client.text('03_demo_second_shipment.sql')
    store(output / 'run.json', report)
    print('Server result set verified and saved.', flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['inspect', 'bootstrap', 'demo', 'collect'])
    parser.add_argument('--schema', required=True)
    parser.add_argument('--cookie', required=True)
    args = parser.parse_args()
    client = College(args.cookie, args.schema)
    output = PROJ / 'server_results'
    output.mkdir(exist_ok=True)
    if args.action == 'inspect':
        print(json.dumps(client.sql('SELECT version() AS version,current_database() AS database_name,current_user AS user_name'), indent=2))
        print('Existing tables:', client.sql("SELECT table_name FROM information_schema.tables WHERE table_schema='" + args.schema + "'"))
    elif args.action == 'bootstrap':
        bootstrap(client, output)
    elif args.action == 'demo':
        result = client.sql(client.text('03_demo_second_shipment.sql'), execute=True)
        store(output / 'demo_operation.json', {'result': result, 'completed_at': datetime.now(timezone.utc).isoformat()})
        collect(client, output)
    else:
        collect(client, output)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
    main()
