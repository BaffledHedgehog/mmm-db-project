"""Render local vector diagrams, preview and PDF without any website writes."""
import json
import re
from pathlib import Path
from playwright.sync_api import sync_playwright
from pypdf import PdfReader

ROOT=Path(__file__).parent
PROJ=ROOT/'mmm_project'
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True)
    page=browser.new_page(viewport={'width':1500,'height':1000},device_scale_factor=1)
    for kind in ['conceptual','logical']:
        svg=(PROJ/(kind+'.svg')).read_text(encoding='utf-8')
        width,height=map(float,re.search(r'<svg width="([\d.]+)pt" height="([\d.]+)pt"',svg).groups())
        page.set_content('<html><meta charset="utf-8"><style>html,body{margin:0;padding:0}svg{display:block}</style><body>'+svg[svg.index('<svg'):])
        page.locator('svg').screenshot(path=str(PROJ/(kind+'.png')))
        page.pdf(path=str(PROJ/(kind+'.pdf')),width=f'{width/72+.02}in',height=f'{height/72+.02}in',margin={'top':'0','bottom':'0','left':'0','right':'0'},print_background=True)
        assert len(PdfReader(PROJ/(kind+'.pdf')).pages)==1
    page.goto((PROJ/'report.html').resolve().as_uri())
    page.screenshot(path=str(PROJ/'report_preview.png'))
    page.locator('details').evaluate_all('(xs)=>xs.forEach(x=>x.open=true)')
    page.pdf(path=str(PROJ/'report.pdf'),format='A4',margin={'top':'14mm','bottom':'14mm','left':'12mm','right':'12mm'},print_background=True)
    image_info=page.locator('img').evaluate_all('(xs)=>xs.map(x=>({src:x.getAttribute("src"),loaded:x.complete&&x.naturalWidth>0}))')
    assert all(x['loaded'] for x in image_info)
    browser.close()
reader=PdfReader(PROJ/'report.pdf')
assert len(reader.pages)>1
assert all((p.extract_text() or '').strip() for p in reader.pages)
(PROJ/'results/render_check.json').write_text(json.dumps({'report_pages':len(reader.pages),'empty_pages':0,'diagrams':image_info,'diagram_pdf_pages':{'conceptual':1,'logical':1}},ensure_ascii=False,indent=2),encoding='utf-8')
print('Rendered two diagram PDFs and report PDF:',len(reader.pages),'pages; no blank pages or broken images.')
