import { PGlite } from '@electric-sql/pglite';
import { instance } from '@viz-js/viz';
import { readFile,writeFile,mkdir,readdir } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import assert from 'node:assert/strict';

const root=new URL('mmm_project/',import.meta.url);
const read=p=>readFile(new URL(p,root),'utf8');
const save=(p,data)=>writeFile(new URL(p,root),data);
await mkdir(new URL('results/',root),{recursive:true});
const db=new PGlite();
const checks=[];
async function check(name,fn){await fn();checks.push({name,passed:true});}
const rows=async q=>(await db.query(q)).rows;
async function rejects(name,sql,code){
  await check(name,async()=>{let error;try{await db.exec(sql);}catch(e){error=e;}assert.ok(error,'query unexpectedly succeeded');assert.equal(error.code,code);});
}
const scalar=async q=>Object.values((await rows(q))[0])[0];
await db.exec('CREATE SCHEMA mmm_local');
await db.exec(await read('01_schema.sql'));
await db.exec(await read('02_seed_before_demo.sql'));
const version=await scalar('SELECT version()');
const before={stock:await rows('SELECT * FROM mmm_local.finished_stock ORDER BY model_code'),fulfillment:await rows('SELECT * FROM mmm_local.order_fulfillment WHERE order_no=7001 ORDER BY line_no'),analytics:await rows(await read('q06_process_analytics.sql'))};
await check('Before demo: 8 units on stock and 8 unshipped on order line 1',async()=>{
  assert.equal(Number(before.stock.find(r=>r.model_code==='001').quantity_on_hand),8);
  assert.deepEqual(before.fulfillment.map(r=>[r.line_no,Number(r.shipped_qty),Number(r.remaining_qty)]),[[1,2,8],[2,0,4]]);
});
await db.exec(await read('03_demo_second_shipment.sql'));
const after={stock:await rows('SELECT * FROM mmm_local.finished_stock ORDER BY model_code'),fulfillment:await rows('SELECT * FROM mmm_local.order_fulfillment WHERE order_no=7001 ORDER BY line_no'),analytics:await rows(await read('q06_process_analytics.sql'))};
await check('Demo posts 3 serial units and reduces stock from 8 to 5',async()=>{
  assert.equal(Number(after.stock.find(r=>r.model_code==='001').quantity_on_hand),5);
  assert.deepEqual(after.fulfillment.map(r=>[r.line_no,Number(r.shipped_qty),Number(r.remaining_qty)]),[[1,5,5],[2,0,4]]);
});
const result={};
for(const name of (await readdir(root)).filter(n=>/^q\d\d_.*\.sql$/.test(n)).sort()){
  const query=await read(name);
  const records=await rows(query);
  result[name]={query,rows:records};
  await save('results/'+name.replace('.sql','.json'),JSON.stringify(records,null,2));
  const columns=Object.keys(records[0]??{});
  const csvEscape=x=>'"'+String(x??'').replaceAll('"','""')+'"';
  const csv=[columns.map(csvEscape).join(','),...records.map(r=>columns.map(c=>csvEscape(r[c] instanceof Date?r[c].toISOString().slice(0,10):r[c])).join(','))].join('\n')+'\n';
  await save('results/'+name.replace('.sql','.csv'),'\uFEFF'+csv);
}
await check('Q1: stock and units for all three materials',async()=>assert.deepEqual(result['q01_material_stock.sql'].rows.map(r=>[r.material_code,Number(r.quantity_on_hand),r.unit]),[['BAT',26,'шт'],['POL',90,'кг'],['WIRE',188,'м']]));
await check('Q2: every catalog model, including no inventory record',async()=>assert.deepEqual(result['q02_finished_stock.sql'].rows.map(r=>[r.model_code,Number(r.quantity_on_hand)]),[['001',5],['002',3],['003',0]]));
await check('Q3: same model in two orders on one day; other day excluded',async()=>assert.deepEqual(result['q03_daily_orders.sql'].rows.map(r=>[r.model_code,Number(r.ordered_qty)]),[['001',16],['002',4]]));
await check('Q4: aggregate lines before daily max, retain ties and inclusive endpoints',async()=>assert.deepEqual(result['q04_production_plan.sql'].rows.map(r=>[r.model_code,Number(r.total_plan),Number(r.max_daily_plan),r.peak_dates]),[['001',25,10,'2026-12-01, 2026-12-03'],['002',8,8,'2026-12-02']]));
await check('Q5: same-day shipments ordered by number and zero-shipment line retained',async()=>assert.deepEqual(result['q05_partial_shipments.sql'].rows.map(r=>[r.line_no,r.shipment_no,Number(r.batch_qty),Number(r.shipped_to_date),Number(r.remaining_qty)]),[[1,1001,2,2,8],[1,1002,3,5,5],[2,null,0,0,4]]));
await check('Q5: both shipments have the same date; untouched line has NULL date',async()=>{
  const a=result['q05_partial_shipments.sql'].rows;
  assert.equal(new Date(a[0].shipped_on).toISOString().slice(0,10),'2026-12-02');
  assert.equal(new Date(a[1].shipped_on).toISOString().slice(0,10),'2026-12-02');
  assert.equal(a[2].shipped_on,null);
});
await check('Q6: after demo 2 open lines, 9 units remain instead of 12',async()=>{
  assert.equal(Number(before.analytics[0].outstanding_units),12);
  assert.equal(Number(after.analytics[0].outstanding_units),9);
  assert.equal(Number(after.analytics[0].outstanding_lines),2);
});
await check('Optional procurement: BAT needs seven units to keep target stock',async()=>assert.equal(Number(result['q07_material_purchase_optional.sql'].rows[0].purchase_qty),7));
await check('Prototype tests precede sales and need no purchase record',async()=>{
  assert.equal(Number(await scalar("SELECT COUNT(*) FROM product_test WHERE model_code='004'")),2);
  assert.equal(Number(await scalar("SELECT COUNT(*) FROM product_registration WHERE model_code='004'")),0);
});
await check('Owner lookup is available by model and serial',async()=>assert.deepEqual(await rows("SELECT o.first_name,o.last_name FROM product_registration r JOIN registered_owner o USING(owner_id) WHERE model_code='001' AND serial_no='TR-0001'"),[{first_name:'Анна',last_name:'Смирнова'}]));
await rejects('Prevent overshipment of order line',"SELECT ship_order_item(9001,7001,1,'2026-12-02',6)",'23514');
await rejects('Insufficient stock rolls back header and partial unit inserts',"SELECT ship_order_item(9002,7002,1,'2026-12-02',6)",'23514');
await check('Failed shipment leaves no header or units and preserves stock',async()=>{
  assert.equal(Number(await scalar('SELECT COUNT(*) FROM shipment WHERE shipment_no IN (9001,9002)')),0);
  assert.equal(Number(await scalar("SELECT quantity_on_hand FROM finished_stock WHERE model_code='001'")),5);
});
await rejects('Reject zero quantity',"SELECT ship_order_item(9003,7001,1,'2026-12-02',0)",'23514');
await rejects('Reject negative quantity',"SELECT ship_order_item(9003,7001,1,'2026-12-02',-1)",'23514');
await rejects('Reject unknown order line',"SELECT ship_order_item(9003,9999,1,'2026-12-02',1)",'23503');
await rejects('Reject repeat execution of same shipment',"SELECT ship_order_item(1002,7001,1,'2026-12-02',1)",'23505');
await rejects('One serial cannot be shipped twice',"INSERT INTO shipment_unit VALUES('001','TR-0001',1002,7001,1)",'23505');
await rejects('Serial must match the order model',"INSERT INTO shipment_unit VALUES('002','SP-0001',1002,7001,1)",'23503');
await rejects('Shipment header and line must belong to the same order',"INSERT INTO shipment_unit VALUES('001','TR-0006',1002,7002,1)",'23503');
await rejects('Shipment cannot precede receipt or order',"SELECT ship_order_item(9004,7001,1,'2026-11-25',1)",'23514');
await rejects('Material stock cannot become negative',"INSERT INTO material_movement(material_code,moved_on,signed_qty,reason,plan_date,line_no) VALUES('BAT','2026-12-02',-100,'issue','2026-12-02',1)",'23514');
await rejects('Material ledger is append-only',"UPDATE material_movement SET signed_qty=0 WHERE material_code='BAT'",'23514');
await rejects('Prototype cannot be received as finished goods',"INSERT INTO inventory_receipt VALUES('004','PROTO-01','2026-12-01','A')",'23514');
await rejects('Prototype cannot be registered as a purchased item',"INSERT INTO product_registration VALUES('004','PROTO-01',1,1,1,'2026-12-01','2026-12-02',5,'parent')",'23514');
await rejects('A child test must identify the child',"INSERT INTO product_test VALUES(99,'004','PROTO-01','2026-12-01Z','X','BRAKE','X','X','child',NULL)",'23514');
await rejects('Unit cannot arrive before manufacture',"INSERT INTO inventory_receipt VALUES('002','SP-LEGACY','2026-10-01','A')",'23514');
await rejects('No duplicate model in an order',"INSERT INTO order_item VALUES(7001,3,'001',1,100)",'23505');
await rejects('Preserve leading-zero model codes',"INSERT INTO product_model VALUES('1','Bad',10,true)",'23514');
await rejects('Cannot lower order quantity below shipped quantity',"UPDATE order_item SET ordered_qty=4 WHERE order_no=7001 AND line_no=1",'23514');
await rejects('Posted shipment header cannot be rewritten',"UPDATE shipment SET shipped_on='2026-11-01' WHERE shipment_no=1002",'23514');
await rejects('Posted receipt cannot be rewritten',"UPDATE inventory_receipt SET received_on='2026-12-10' WHERE model_code='001' AND serial_no='TR-0001'",'23514');

const columns=await rows(`SELECT table_name,column_name,data_type,is_nullable,column_default
FROM information_schema.columns WHERE table_schema='mmm_local'
AND table_name IN (SELECT table_name FROM information_schema.tables WHERE table_schema='mmm_local' AND table_type='BASE TABLE')
ORDER BY table_name,ordinal_position`);
const pk=await rows(`SELECT tc.table_name,kcu.column_name FROM information_schema.table_constraints tc
JOIN information_schema.key_column_usage kcu USING(constraint_catalog,constraint_schema,constraint_name)
WHERE tc.table_schema='mmm_local' AND tc.constraint_type='PRIMARY KEY' ORDER BY tc.table_name,kcu.ordinal_position`);
const fks=await rows(`SELECT c.conrelid::regclass::text AS child,c.confrelid::regclass::text AS parent,
pg_get_constraintdef(c.oid) AS definition FROM pg_constraint c JOIN pg_namespace n ON n.oid=c.connamespace
WHERE n.nspname='mmm_local' AND c.contype='f' ORDER BY child,parent`);
const names=[...new Set(columns.map(c=>c.table_name))];
const counts={};const snapshot={};
for(const name of names){snapshot[name]=await rows('SELECT * FROM '+name+' ORDER BY 1,2');counts[name]=snapshot[name].length;}
await save('results/final_data.json',JSON.stringify(snapshot,null,2));
await save('results/data_dictionary.json',JSON.stringify({columns,pk,fks},null,2));
const esc=s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
let dot='digraph Logical { graph [rankdir=LR, bgcolor="white",nodesep=.35,ranksep=1]; node [shape=plain,fontname="Arial",fontsize=11]; edge [fontname="Arial",fontsize=9,color="#64748b"];\n';
for(const table of names){
  const fields=columns.filter(c=>c.table_name===table).map(c=>{
    const key=pk.some(k=>k.table_name===table&&k.column_name===c.column_name)?'PK ':'';
    return `<TR><TD ALIGN="LEFT">${esc(key+c.column_name)}</TD><TD ALIGN="LEFT">${esc(c.data_type+(c.is_nullable==='NO'?' NN':''))}</TD></TR>`;
  }).join('');
  dot+=`"${table}" [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="5"><TR><TD COLSPAN="2" BGCOLOR="#dbeafe"><B>${table}</B></TD></TR>${fields}</TABLE>>];\n`;
}
for(const fk of fks)dot+=`"${fk.child}" -> "${fk.parent}" [label="${esc(fk.definition)}",arrowsize=.6];\n`;
dot+='}\n';
await save('logical.dot',dot);
const viz=await instance();
await save('logical.svg',viz.renderString(dot,{format:'svg'}));
// Conceptual links show participation min/max, independent of physical FK columns.
const concepts={Model:'Модель продукции',Retailer:'Торговое предприятие',Order:'Заказ',OrderLine:'Позиция заказа',Shipment:'Отгрузка',Unit:'Изделие',Receipt:'Приёмка на склад',Material:'Материал',Plan:'План выпуска',Line:'Сборочная линия',Movement:'Движение материала',Owner:'Покупатель',Child:'Основной пользователь',Registration:'Регистрация покупки',Ticket:'Обращение',Fault:'Тип неисправности',Center:'Сервисный центр',Test:'Испытание',TestType:'Вид испытания',Rep:'Торговый представитель',Answer:'Ответ анкеты',Option:'Вариант анкеты'};
const links=[['Retailer','Order','1','0..N','размещает'],['Rep','Order','0..1','0..N','принимает'],['Order','OrderLine','1','0..N','содержит'],['Model','OrderLine','1','0..N','заказывают'],['Order','Shipment','1','0..N','отгружается'],['Shipment','Unit','0..1','0..N','передаёт'],['OrderLine','Unit','0..1','0..N','исполняется'],['Model','Unit','1','0..N','определяет'],['Unit','Receipt','1','0..1','принимается'],['Model','Material','0..N','0..N','норма расхода'],['Line','Plan','1','0..N','загружена'],['Model','Plan','1','0..N','планируется'],['Material','Movement','1','0..N','движение'],['Plan','Movement','0..1','0..N','выдача'],['Owner','Registration','1','0..N','заполняет'],['Child','Registration','1','0..N','использует'],['Retailer','Registration','1','0..N','продал'],['Unit','Registration','1','0..1','регистрируется'],['Unit','Ticket','1','0..N','неисправность'],['Fault','Ticket','1','0..N','классифицирует'],['Center','Ticket','0..1','0..N','направление'],['Unit','Test','1','0..N','испытывается'],['TestType','Test','1','0..N','методика'],['Child','Test','0..1','0..N','участвует'],['Registration','Answer','1','0..N','анкета'],['Option','Answer','1','0..N','выбран']];
let cdot='digraph Conceptual { graph [rankdir=LR,bgcolor="white",nodesep=.5,ranksep=1.0]; node [shape=box,style="rounded,filled",fillcolor="#eff6ff",fontname="Arial",fontsize=14]; edge [fontname="Arial",fontsize=11,arrowsize=.6];\n';
for(const [id,title] of Object.entries(concepts))cdot+=`${id} [label="${title}"];\n`;
for(const [a,b,aPerB,bPerA,label] of links)cdot+=`${a} -> ${b} [label="${label}\\n${aPerB} → ${bPerA}"];\n`;
cdot+='}\n';
await save('conceptual.dot',cdot);await save('conceptual.svg',viz.renderString(cdot,{format:'svg'}));
await save('conceptual_links.json',JSON.stringify(links,null,2));
const hashes={};
for(const f of (await readdir(root)).filter(n=>n.endsWith('.sql')))hashes[f]=createHash('sha256').update((await read(f)).replaceAll('\r\n','\n')).digest('hex');
const output={date:'2026-12-07',engine:'PGlite 0.5.13',postgres_version:version,remote_execution:false,before,after,queries:result,checks,passed:checks.length,table_count:names.length,row_counts:counts,sql_hash_line_endings:'LF',sql_sha256:hashes};
await save('results/run.json',JSON.stringify(output,null,2));
await db.close();
console.log(`MMM PASS: ${checks.length} checks, ${names.length} tables, 6 required queries plus optional procurement.`);
