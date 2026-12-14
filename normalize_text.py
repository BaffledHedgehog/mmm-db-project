"""Keep generated project text in Russian letters and keyboard punctuation."""
from pathlib import Path
from check_encoding import LATEX,keyboard_char
ROOT=Path(__file__).parent
SUFFIXES={'.py','.mjs','.sql','.md','.txt','.json','.dot','.drawio','.svg','.html','.ipynb','.csv'}
REPLACE={0x2014:'-',0x2013:'-',0x2011:'-',0x2010:'-',0x2018:"'",0x2019:"'",0x201c:'"',0x201d:'"',0xab:'"',0xbb:'"',0xa0:' ',0x2026:'...',0x2192:'->',0x2194:'<->',0x2264:'<=',0x2265:'>=',0x2116:'N',0xb7:'*'}
def clean(s):
    def prose(part):
        part=part.translate(REPLACE)
        bad=sorted({c for c in part if not keyboard_char(c)})
        if bad:
            raise ValueError('Unexpected characters: '+', '.join('U+%04X'%ord(c) for c in bad))
        return part
    result=[];pos=0
    for match in LATEX.finditer(s):
        result.extend([prose(s[pos:match.start()]),match.group(0)])
        pos=match.end()
    result.append(prose(s[pos:]))
    return ''.join(result)
def main():
    count=0
    for p in ROOT.rglob('*'):
        if not p.is_file() or p.suffix not in SUFFIXES or any(x in p.parts for x in ['.git','node_modules','.private','__pycache__']):continue
        data=p.read_text(encoding='utf-8-sig');result=clean(data)
        if result!=data:p.write_text(result,encoding='utf-8',newline='\n');count+=1
    print('Normalized',count,'text files.')
if __name__=='__main__':main()
