"""Keep generated project text in Russian letters and keyboard punctuation."""
from pathlib import Path
ROOT=Path(__file__).parent
SUFFIXES={'.py','.mjs','.sql','.md','.txt','.json','.dot','.drawio','.svg','.html','.ipynb','.csv'}
REPLACE={0x2014:'-',0x2013:'-',0x2011:'-',0x2010:'-',0x2018:"'",0x2019:"'",0x201c:'"',0x201d:'"',0xab:'"',0xbb:'"',0xa0:' ',0x2026:'...',0x2192:'->',0x2194:'<->',0x2264:'<=',0x2265:'>=',0x2116:'N',0xb7:'*'}
def clean(s):
    s=s.translate(REPLACE)
    return ''.join(c for c in s if c in '\n\r\t' or 32<=ord(c)<=126 or 0x410<=ord(c)<=0x44f or c in 'Ёё')
def main():
    count=0
    for p in ROOT.rglob('*'):
        if not p.is_file() or p.suffix not in SUFFIXES or any(x in p.parts for x in ['.git','node_modules','.private','__pycache__']):continue
        data=p.read_text(encoding='utf-8-sig');result=clean(data)
        if result!=data:p.write_text(result,encoding='utf-8',newline='\n');count+=1
    print('Normalized',count,'text files.')
if __name__=='__main__':main()
