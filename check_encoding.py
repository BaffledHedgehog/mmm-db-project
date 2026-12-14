"""Check project text, notebooks, documents and archive contents."""
import argparse
import html
import io
import json
import re
import subprocess
import sys
import zipfile
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree

from pypdf import PdfReader

ROOT=Path(__file__).parent
LATEX=re.compile(r'\$\$.*?\$\$|\\\[.*?\\\]|\\\(.*?\\\)|(?<!\\)\$(?!\$).*?(?<!\\)\$',re.S)
MOJIBAKE=('\u0420\u045f','\u0420\u040e','\u0421\u0402','\u0421\u0403')

def keyboard_char(c):
    return c in '\n\r\t' or 32<=ord(c)<=126 or 0x410<=ord(c)<=0x44f or c in '\u0401\u0451'

def text_issues(text, *, style=True, javascript=False):
    issues=[]
    for line_no,line in enumerate(text.splitlines(),1):
        questions=re.findall(r'\?{2,}',line)
        if any(len(q)>2 or not javascript for q in questions):
            issues.append((line_no,'Repeated question marks'))
        if '\ufffd' in line:
            issues.append((line_no,'Unicode replacement character'))
        if any(x in line for x in MOJIBAKE):
            issues.append((line_no,'Possible mojibake'))
    if style:
        visible=LATEX.sub('',text)
        bad=sorted({c for c in visible if not keyboard_char(c)})
        if bad:
            issues.append((0,'Non-keyboard characters: '+', '.join('U+%04X'%ord(c) for c in bad)))
    return issues

def strings(value):
    if isinstance(value,str):yield value
    elif isinstance(value,list):
        for item in value:yield from strings(item)
    elif isinstance(value,dict):
        for key,item in value.items():
            yield key
            yield from strings(item)

class Audit:
    def __init__(self):
        self.counts=Counter()
        self.findings=[]
        self.originals=[]

    def check(self,name,text,**options):
        self.findings.extend({'file':name,'line':line,'issue':issue} for line,issue in text_issues(text,**options))

    def file(self,name,data,depth=0):
        suffix=Path(name).suffix.lower()
        original=name.startswith('sources/') and suffix=='.docx'
        if suffix=='.docx':
            self.counts['docx']+=1
            if original:self.originals.append(name)
            with zipfile.ZipFile(io.BytesIO(data)) as archive:
                for member in archive.namelist():
                    if member.startswith('word/') and member.endswith('.xml'):
                        root=ElementTree.fromstring(archive.read(member))
                        text='\n'.join(e.text or '' for e in root.iter() if e.tag.endswith('}t'))
                        self.check(name+'!'+member,text,style=not original)
            return
        if suffix=='.pdf':
            self.counts['pdf']+=1
            for i,page in enumerate(PdfReader(io.BytesIO(data)).pages,1):
                self.check(name+'!page'+str(i),page.extract_text() or '')
            return
        if suffix=='.zip':
            if depth>=5:raise ValueError('Nested archive limit')
            self.counts['zip']+=1
            with zipfile.ZipFile(io.BytesIO(data)) as archive:
                if archive.testzip():raise ValueError('Corrupt archive: '+name)
                for member in archive.namelist():
                    if not member.endswith('/'):self.file(name+'!'+member,archive.read(member),depth+1)
            return
        if suffix in {'.png','.jpg','.jpeg'}:
            self.counts['image']+=1
            return
        try:text=data.decode('utf-8-sig')
        except UnicodeDecodeError as error:
            self.findings.append({'file':name,'issue':'Invalid UTF-8: '+str(error)})
            return
        self.counts['text']+=1
        self.check(name,text,javascript=suffix in {'.js','.mjs'})
        if suffix in {'.json','.ipynb'}:
            decoded=json.loads(text)
            # Also inspect escaped JSON strings and notebook cell sources.
            for value in strings(decoded):self.check(name+'!decoded',value,javascript=suffix=='.json')
        elif suffix in {'.html','.svg','.drawio'}:
            self.check(name+'!entities',html.unescape(text))

def self_test():
    assert not text_issues('Русский текст, числа 123 и обычный дефис - все читается.')
    assert text_issues('?'*4)
    assert text_issues('\ufffd')
    assert text_issues('\u2014')
    assert text_issues('\u0420\u045f')
    assert not text_issues(r'$x \leq y$ and \(a+b\)')
    assert not text_issues('$'+chr(0x3b1)+'$')
    assert text_issues(chr(0x3b1))
    assert not text_issues('a'+'?'*2+'b',javascript=True)
    assert not text_issues('a'+'?'*2+'=b',javascript=True)
    assert text_issues('?'*3,javascript=True)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--github',action='store_true')
    parser.add_argument('--report',type=Path)
    args=parser.parse_args()
    self_test()
    listed=subprocess.check_output(['git','ls-files','--cached','--others','--exclude-standard','-z'],cwd=ROOT)
    paths=sorted({x for x in listed.decode('utf-8').split('\0') if x and (ROOT/x).is_file()})
    audit=Audit()
    for name in paths:
        if args.report and (ROOT/name).resolve()==args.report.resolve():continue
        audit.file(name,(ROOT/name).read_bytes())
    metadata=None
    if args.github:
        from github_metadata import session,REPO
        response=session().get('https://api.github.com/repos/'+REPO,timeout=30)
        response.raise_for_status();remote=response.json()
        metadata={key:remote.get(key) for key in ['name','description','private']}
        expected=json.loads((ROOT/'repository.json').read_text(encoding='utf-8'))
        audit.check('GitHub description',metadata['description'] or '')
        if metadata!=expected:audit.findings.append({'file':'GitHub metadata','issue':'Does not match repository.json'})
    result={'files':len(paths),'checked':dict(audit.counts),'original_source_documents':audit.originals,
            'github':metadata,'findings':audit.findings}
    if args.report:
        args.report.parent.mkdir(parents=True,exist_ok=True)
        args.report.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return bool(audit.findings)

if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    raise SystemExit(main())
