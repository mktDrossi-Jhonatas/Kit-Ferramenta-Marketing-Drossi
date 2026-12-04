// troca os 7 ambientes da 34015 (puff abaixado 15 px, aprovado). guarda o estado anterior.
import fs from 'fs';
const API='http://localhost:3700/api/produto/';
const get=async(id)=>await(await fetch(API+id)).json();
const lerE=()=>{const e=JSON.parse(fs.readFileSync('../../data/estado.json','utf8'));return e.produtos||e};
const j=await get('elisa-38'),e=j.estado,dir=j.dados.pasta.split(String.fromCharCode(92)).join('/')+'/';
if(e.runs.some(r=>r.status==='rodando'))throw new Error('em andamento');
const velhosAmb=e.final.itens.filter(i=>i.tipo==='ambiente').map(i=>i.rel);
const dep=Object.entries(lerE()).filter(([id,s])=>Object.keys(s.reaproveitados||{}).some(k=>velhosAmb.some(v=>k==='elisa-38|'+v))).map(x=>x[0]);
console.log('quem reaproveita estes ambientes:',dep.join(',')||'ninguem','| escolhas amb',JSON.stringify(Object.fromEntries(Object.entries(e.escolhas||{}).filter(([k])=>/ambiente/.test(k)))),'| origem',JSON.stringify(Object.fromEntries(Object.entries(e.coresOrigem||{}).filter(([k])=>/ambiente/.test(k)))));
fs.writeFileSync('estado_antes_troca_amb_34015.json',JSON.stringify({escolhas:e.escolhas,final:e.final,etapas:e.etapas,coresOrigem:e.coresOrigem},null,1),{flag:'wx'});
const esc={},ori={...(e.coresOrigem||{})},novos=new Set(),velhos=[];
const itens=e.final.itens.map(i=>{if(i.tipo!=='ambiente')return i;const rel='_novas/'+i.cor.replace(/ /g,'-')+'_ambiente_abaixado_v1.png';if(!fs.existsSync(dir+rel))throw new Error('falta '+rel);
 velhos.push(i.rel);novos.add(rel);esc[i.cor+'|ambiente']=rel.slice(7);if(ori[i.cor+'|ambiente'])ori[i.cor+'|ambiente']=rel;return{...i,rel}});
if(velhos.length!==7)throw new Error('esperava 7, achei '+velhos.length);
const r=await fetch(API+'elisa-38/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({escolhas:esc,coresOrigem:ori,final:{itens,removidos:[...new Set([...(e.final.removidos||[]).filter(x=>!novos.has(x)),...velhos])]}})});
if(!r.ok)throw new Error(r.status+' '+await r.text());
await new Promise(s=>setTimeout(s,3000));
const d=(await get('elisa-38')).estado;console.log('final',d.final.itens.length,d.final.itens.filter(i=>i.tipo==='ambiente').map(i=>i.rel).join(' '),'| etapas',Object.values(d.etapas||{}).join(','));
