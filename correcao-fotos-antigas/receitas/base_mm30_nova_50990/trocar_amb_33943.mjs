// troca os 7 ambientes na elisa-10 (33943, 25 px aprovado); o app atualiza quem reaproveita; depois repoe a ordem. guarda o estado anterior.
import fs from 'fs';
const API='http://localhost:3700/api/produto/';
const get=async(id)=>await(await fetch(API+id)).json();
const post=async(id,b)=>{const r=await fetch(API+id+'/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)});if(!r.ok)throw new Error(id+' '+r.status+' '+await r.text())};
const dormir=(ms)=>new Promise(s=>setTimeout(s,ms));
const lerE=()=>{const e=JSON.parse(fs.readFileSync('../../data/estado.json','utf8'));return e.produtos||e};
const j=await get('elisa-10'),e=j.estado,dir=j.dados.pasta.split(String.fromCharCode(92)).join('/')+'/';
const velhosAmb=e.final.itens.filter(i=>i.tipo==='ambiente').map(i=>i.rel);
if(velhosAmb.length!==7)throw new Error('esperava 7, achei '+velhosAmb.length);
const DEP=Object.entries(lerE()).filter(([id,s])=>Object.keys(s.reaproveitados||{}).some(k=>velhosAmb.some(v=>k==='elisa-10|'+v))).map(x=>x[0]);
console.log('quem reaproveita:',DEP.join(',')||'ninguem');
const todos=['elisa-10',...DEP];
const antes=Object.fromEntries(todos.map(id=>{const s=lerE()[id];return[id,{final:s.final,escolhas:s.escolhas,etapas:s.etapas,reaproveitados:s.reaproveitados,coresOrigem:s.coresOrigem}]}));
for(const id of todos)if((lerE()[id].runs||[]).some(r=>r.status==='rodando'))throw new Error('em andamento '+id);
fs.writeFileSync('estado_antes_troca_amb_33943.json',JSON.stringify(antes,null,1),{flag:'wx'});
const esc={},ori={...(e.coresOrigem||{})},novos=new Set(),velhos=[],troca={};
const itens=e.final.itens.map(i=>{if(i.tipo!=='ambiente')return i;const rel='_novas/'+i.cor.replace(/ /g,'-')+'_ambiente_descido_v1.png';if(!fs.existsSync(dir+rel))throw new Error('falta '+rel);
 velhos.push(i.rel);novos.add(rel);troca['elisa-10|'+i.rel]='elisa-10|'+rel;esc[i.cor+'|ambiente']=rel.slice(7);if(ori[i.cor+'|ambiente'])ori[i.cor+'|ambiente']=rel;return{...i,rel}});
await post('elisa-10',{escolhas:esc,coresOrigem:ori,final:{itens,removidos:[...new Set([...(e.final.removidos||[]).filter(x=>!novos.has(x)),...velhos])]}});
for(let k=0;k<20;k++){await dormir(3000);for(const d of DEP)await get(d);const E=lerE();
 if(DEP.every(d=>Object.entries(antes[d].reaproveitados).every(([x])=>!(x in troca)||(E[d].reaproveitados||{})[troca[x]])&&!Object.keys(E[d].reaproveitados||{}).some(x=>x in troca)))break;if(k===19)console.log('AVISO: sincronizacao incompleta')}
for(const d of DEP){const q=await get(d),est=q.estado,a=antes[d],mapa={};
 for(const [x,rel] of Object.entries(a.reaproveitados))if(x in troca){const n=(est.reaproveitados||{})[troca[x]];if(n)mapa[rel]=n;else console.log(d,'SEM COPIA NOVA',x)}
 const atual=new Map(est.final.itens.map(i=>[i.rel,i])),usados=new Set(),ord=[];
 for(const i of a.final.itens){const it=atual.get(mapa[i.rel]||i.rel);if(it){ord.push(it);usados.add(it.rel)}else console.log(d,'item saiu:',i.rel)}
 const extras=est.final.itens.filter(i=>!usados.has(i.rel));for(const i of extras)console.log(d,'item a mais:',i.tipo,i.cor,i.rel);
 await post(d,{final:{itens:[...ord,...extras],removidos:est.final.removidos||[]}});}
await dormir(4000);
const dirDe=(q)=>q.dados.pasta.split(String.fromCharCode(92)).join('/')+'/';
const origem=(await get('elisa-10')).estado.final.itens.filter(i=>i.tipo==='ambiente').map(i=>fs.statSync(dir+i.rel).size);
for(const id of todos){const q=await get(id),f=q.estado.final.itens,am=f.filter(i=>i.tipo==='ambiente');
 console.log(id,'final',antes[id].final.itens.length,'->',f.length,'| ambientes',am.length,'identicos aos novos',am.filter(i=>origem.includes(fs.statSync(dirDe(q)+i.rel).size)).length,'| etapas mudaram',JSON.stringify(antes[id].etapas)!==JSON.stringify(q.estado.etapas),'|',am[0].rel)}
