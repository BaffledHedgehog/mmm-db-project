"""Read or restore repository metadata from a UTF-8 file."""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
import requests

ROOT=Path(__file__).parent
REPO='BaffledHedgehog/mmm-db-project'

def session():
    token=os.environ.get('GITHUB_TOKEN')
    if not token:
        env=os.environ.copy()
        env.update(GIT_TERMINAL_PROMPT='0',GCM_INTERACTIVE='Never')
        result=subprocess.run(['git','-c','credential.interactive=false','credential','fill'],
            input='protocol=https\nhost=github.com\n\n',text=True,capture_output=True,check=True,env=env)
        credential=dict(line.split('=',1) for line in result.stdout.splitlines() if '=' in line)
        token=credential['password']
    s=requests.Session()
    s.headers.update({'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json'})
    return s

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--fix',action='store_true')
    args=parser.parse_args()
    expected=json.loads((ROOT/'repository.json').read_text(encoding='utf-8'))
    s=session();url='https://api.github.com/repos/'+REPO
    result=s.get(url,timeout=30);result.raise_for_status();before=result.json()
    assert before['private'] is True
    print(json.dumps({'repository':REPO,'description':before['description'],'private':before['private']},ensure_ascii=False))
    if args.fix:
        result=s.patch(url,json={'description':expected['description']},timeout=30)
        result.raise_for_status()
        result=s.get(url,timeout=30);result.raise_for_status();after=result.json()
        assert after['description']==expected['description'] and after['private'] is True
        print('Verified description:',after['description'])

if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
