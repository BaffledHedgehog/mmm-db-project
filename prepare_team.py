"""Generate upload-ready local copies; never connects to or writes to SQL College."""
import argparse
import re
from pathlib import Path
from deploy_sqlcollege import College

parser=argparse.ArgumentParser()
parser.add_argument('--schema',required=True,help='Exact shared schema assigned by SQL College')
args=parser.parse_args()
if not re.fullmatch(r'[a-z_][a-z0-9_]{0,62}',args.schema):
    parser.error('Use the exact lower-case PostgreSQL identifier assigned by the service')
root=Path(__file__).parent
out=root/'for_server'/args.schema
out.mkdir(parents=True,exist_ok=True)
files=['01_schema.sql','02_seed_before_demo.sql','03_demo_second_shipment.sql','project_MMM_local.ipynb']
files += [p.name for p in sorted((root/'mmm_project').glob('q*.sql'))]
client=College.__new__(College)
client.schema=args.schema
for name in files:
    content=client.text(name) if name.endswith('.sql') else (root/'mmm_project'/name).read_text(encoding='utf-8').replace('vaxge_0141',args.schema)
    (out/name).write_text(content,encoding='utf-8')
print('Local files only:',out)
print('The shared schema must already exist and be empty. Execute 01, 02, then 03.')
