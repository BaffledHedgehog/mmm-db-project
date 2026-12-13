import { PGlite } from '@electric-sql/pglite';
import { instance } from '@viz-js/viz';
import { readFile,writeFile,mkdir,readdir } from 'node:fs/promises';
import assert from 'node:assert/strict';
const root=new URL('mmm_project/',import.meta.url);
const read=p=>readFile(new URL(p,root),'utf8');
const save=(p,d)=>writeFile(new URL(p,root),d);
await mkdir(new URL('results/',root),{recursive:true});
const db=new PGlite();
const rows=async q=>(await db.query(q)).rows;
const checks=[];
async function check(name,fn){await fn();checks.push({name,passed:true});}
async function reject(name,sql,code){await check(name,async()=>{let e;try{await db.exec(sql);}catch(x){e=x;}assert.ok(e);assert.equal(e.code,code);});}
const balance=`SELECT i.model_code,i.quantity AS ordered_qty,COUNT(s.serial_no)::int AS shipped_qty,
 i.quantity-COUNT(s.serial_no)::int AS remaining_qty FROM order_item i LEFT JOIN shipment_vehicle s
 ON s.order_no=i.order_no AND s.model_code=i.model_code WHERE i.order_no=7001
 GROUP BY i.model_code,i.quantity ORDER BY i.model_code`;
async function snapshot(){return {stock:await rows(await read('q02_finished_stock.sql')),fulfillment:await rows(balance),analytics:await rows(await read('q06_process_analytics.sql'))};}
await db.exec('CREATE SCHEMA mmm_local');
await db.exec(await read('01_schema.sql'));
await db.exec(await read('02_seed_before_demo.sql'));
const before=await snapshot();
await check('Before shipment',async()=>assert.deepEqual(before.fulfillment.map(r=>[r.model_code,r.shipped_qty,r.remaining_qty]),[['001',2,8],['002',0,4]]));
await db.exec(await read('03_demo_second_shipment.sql'));
const after=await snapshot();
await check('After shipment',async()=>assert.deepEqual(after.fulfillment.map(r=>[r.model_code,r.shipped_qty,r.remaining_qty]),[['001',5,5],['002',0,4]]));
const queries={};
for(const name of (await readdir(root)).filter(n=>/^q\d\d.*\.sql$/.test(n)).sort()){
 const query=await read(name), records=await rows(query);queries[name]={query,rows:records};
 await save('results/'+name.replace('.sql','.json'),JSON.stringify(records,null,2));
 const columns=Object.keys(records[0]);const csv=x=>'"'+String(x??'').replaceAll('"','""')+'"';
 await save('results/'+name.replace('.sql','.csv'),'\uFEFF'+[columns.map(csv).join(','),...records.map(r=>columns.map(c=>csv(r[c] instanceof Date?r[c].toISOString().slice(0,10):r[c])).join(','))].join('\n')+'\n');
}
await check('Material balances',async()=>assert.deepEqual(queries['q01_material_stock.sql'].rows.map(r=>[r.material_code,Number(r.stock_qty)]),[['BAT',26],['POL',90],['WIRE',188]]));
await check('Catalog includes zero stock',async()=>assert.deepEqual(queries['q02_finished_stock.sql'].rows.map(r=>[r.model_code,Number(r.stock_qty)]),[['001',5],['002',3],['003',0]]));
await check('Orders on selected day',async()=>assert.deepEqual(queries['q03_daily_orders.sql'].rows.map(r=>[r.model_code,Number(r.ordered_qty)]),[['001',16],['002',4]]));
await check('Both peak dates and all lines',async()=>assert.deepEqual(queries['q04_production_plan.sql'].rows.map(r=>[r.model_code,Number(r.total_plan),Number(r.max_daily_plan),new Date(r.peak_date).toISOString().slice(0,10)]),[['001',25,10,'2026-12-01'],['001',25,10,'2026-12-03'],['002',8,8,'2026-12-02']]));
await check('Two batches and an unshipped model',async()=>assert.deepEqual(queries['q05_partial_shipments.sql'].rows.map(r=>[r.model_code,r.shipment_no,Number(r.batch_qty),Number(r.shipped_to_date),Number(r.remaining_qty)]),[['001',1001,2,2,8],['001',1002,3,5,5],['002',null,0,0,4]]));
await check('Nine units remain',async()=>assert.equal(Number(queries['q06_process_analytics.sql'].rows[0].outstanding_units),9));
await reject('Cannot ship the same vehicle twice',"INSERT INTO shipment_vehicle VALUES('001','TR-0001',1002,7001)",'23505');
await reject('Cannot ship an unordered model',"INSERT INTO shipment_vehicle VALUES('002','SP-0001',1002,7002)",'23503');
await reject('Stock cannot be negative',"UPDATE material SET stock_qty=-1 WHERE material_code='BAT'",'23514');
await reject('Order quantity must be positive',"INSERT INTO order_item VALUES(7003,'002',0,100)",'23514');
await reject('Prototype is not finished stock',"INSERT INTO vehicle VALUES('004','TEST','2026-01-01',true,true)",'23514');
await check('Prototype can be tested before purchase',async()=>assert.equal((await rows("SELECT COUNT(*)::int AS n FROM product_test WHERE model_code='004'"))[0].n,2));
const columns=await rows(`SELECT table_name,column_name,data_type,is_nullable FROM information_schema.columns
 WHERE table_schema='mmm_local' ORDER BY table_name,ordinal_position`);
const pk=await rows(`SELECT tc.table_name,kcu.column_name FROM information_schema.table_constraints tc
 JOIN information_schema.key_column_usage kcu USING(constraint_catalog,constraint_schema,constraint_name)
 WHERE tc.table_schema='mmm_local' AND tc.constraint_type='PRIMARY KEY' ORDER BY tc.table_name,kcu.ordinal_position`);
const fks=await rows(`SELECT c.conrelid::regclass::text AS child,c.confrelid::regclass::text AS parent,
 pg_get_constraintdef(c.oid) AS definition FROM pg_constraint c JOIN pg_namespace n ON n.oid=c.connamespace
 WHERE n.nspname='mmm_local' AND c.contype='f' ORDER BY child,parent`);
const names=[...new Set(columns.map(c=>c.table_name))];assert.equal(names.length,17);
const data={};for(const table of names)data[table]=await rows('SELECT * FROM '+table+' ORDER BY 1,2');
await save('results/final_data.json',JSON.stringify(data,null,2));
await save('results/data_dictionary.json',JSON.stringify({columns,pk,fks},null,2));
const esc=s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
let logical='digraph Logical {graph [rankdir=LR,bgcolor="white",nodesep=.35,ranksep=1];node [shape=plain,fontname="Arial",fontsize=11];edge [fontname="Arial",fontsize=9];\n';
for(const t of names){const fields=columns.filter(c=>c.table_name===t).map(c=>`<TR><TD ALIGN="LEFT">${pk.some(k=>k.table_name===t&&k.column_name===c.column_name)?'PK ':''}${c.column_name}</TD><TD ALIGN="LEFT">${c.data_type}${c.is_nullable==='NO'?' NN':''}</TD></TR>`).join('');logical+=`"${t}" [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="5"><TR><TD COLSPAN="2" BGCOLOR="#dbeafe"><B>${t}</B></TD></TR>${fields}</TABLE>>];\n`;}
for(const f of fks)logical+=`"${f.child}" -> "${f.parent}" [label="${esc(f.definition)}"];\n`;logical+='}';
const concepts={Model:'Модель',Material:'Материал',Line:'Линия',Plan:'План выпуска',Issue:'Выдача материала',Retailer:'Магазин',Order:'Заказ',Item:'Позиция заказа',Vehicle:'Изделие',Shipment:'Отгрузка',Buyer:'Покупатель',Registration:'Регистрация',Fault:'Тип неисправности',Complaint:'Обращение',Test:'Испытание'};
const links=[['Model','Material','0..N','0..N','норма расхода'],['Line','Plan','1','0..N','выпускает'],['Model','Plan','1','0..N','запланирована'],['Plan','Issue','1','0..N','выданы материалы'],['Material','Issue','1','0..N','выдан'],['Retailer','Order','1','0..N','размещает'],['Order','Item','1','0..N','содержит'],['Model','Item','1','0..N','заказана'],['Model','Vehicle','1','0..N','выпущено'],['Order','Shipment','1','0..N','отгружается'],['Shipment','Vehicle','0..1','0..N','передает'],['Item','Vehicle','0..1','0..N','исполняется'],['Buyer','Registration','1','0..N','регистрирует'],['Retailer','Registration','1','0..N','продал'],['Vehicle','Registration','1','0..1','куплено'],['Vehicle','Complaint','1','0..N','неисправность'],['Fault','Complaint','1','0..N','вид'],['Vehicle','Test','1','0..N','испытано']];
let conceptual='digraph Conceptual {graph [rankdir=LR,bgcolor="white",nodesep=.5,ranksep=1];node [shape=box,style="rounded,filled",fillcolor="#eff6ff",fontname="Arial",fontsize=14];edge [fontname="Arial",fontsize=11];\n';
for(const [id,title] of Object.entries(concepts))conceptual+=`${id} [label="${title}"];\n`;
for(const [a,b,x,y,label] of links)conceptual+=`${a} -> ${b} [label="${label}\\n${x} : ${y}"];\n`;conceptual+='}';
const viz=await instance();for(const [name,dot] of [['logical',logical],['conceptual',conceptual]]){await save(name+'.dot',dot);await save(name+'.svg',viz.renderString(dot,{format:'svg'}));}
await save('conceptual_links.json',JSON.stringify(links,null,2));
await save('results/run.json',JSON.stringify({date:'2026-12-14',engine:'PGlite 0.5.13',postgres_version:(await rows('SELECT version() AS v'))[0].v,remote_execution:false,before,after,queries,checks,passed:checks.length,table_count:17},null,2));
await db.close();console.log(`PASS: ${checks.length} checks, 17 tables, 6 queries.`);
