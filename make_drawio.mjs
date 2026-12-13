import { instance } from '@viz-js/viz';
import {readFile,writeFile} from 'node:fs/promises';
const root=new URL('mmm_project/',import.meta.url),viz=await instance();
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
for(const name of ['conceptual','logical']){
 const g=viz.renderJSON(await readFile(new URL(name+'.dot',root),'utf8'));
 const height=Number(g.bb.split(',')[3]),scale=1.6;
 let xml='<mxfile host="app.diagrams.net"><diagram name="'+name+'" id="'+name+'"><mxGraphModel grid="1" gridSize="10" page="0"><root><mxCell id="0"/><mxCell id="1" parent="0"/>';
 for(const n of g.objects){
  const [x,y]=n.pos.split(',').map(Number),w=Number(n.width)*72*scale,h=Number(n.height)*72*scale;
  const value=name==='logical'?n.label.replaceAll('<TABLE','<table').replaceAll('</TABLE>','</table>'):n.label;
  xml+=`<mxCell id="n${n._gvid}" value="${esc(value)}" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#eff6ff;strokeColor=#334155;fontFamily=Arial;fontSize=14;" vertex="1" parent="1"><mxGeometry x="${x*scale-w/2}" y="${(height-y)*scale-h/2}" width="${w}" height="${h}" as="geometry"/></mxCell>`;
 }
 for(const e of g.edges)xml+=`<mxCell id="e${e._gvid}" value="${esc((e.label||'').replaceAll('\\n',' '))}" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;endArrow=block;fontFamily=Arial;fontSize=12;labelBackgroundColor=#ffffff;" edge="1" parent="1" source="n${e.tail}" target="n${e.head}"><mxGeometry relative="1" as="geometry"/></mxCell>`;
 xml+='</root></mxGraphModel></diagram></mxfile>';
 await writeFile(new URL(name+'.drawio',root),xml);console.log(name,g.objects.length,'editable entities');
}
