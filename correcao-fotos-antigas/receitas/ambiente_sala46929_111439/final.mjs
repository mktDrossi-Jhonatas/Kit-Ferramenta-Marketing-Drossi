// poe os 8 ambientes aprovados da 111439 na final e aprova as etapas (croqui fica para o fim)
import fs from 'fs';
const api='http://localhost:3700/api/produto/marisa-36';
const j=async()=>await(await fetch(api)).json();
const post=async(b)=>{const r=await fetch(api+'/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)});if(!r.ok)throw new Error(r.status+' '+await r.text())};
const p=await j(),e=p.estado,dir=p.dados.pasta.split(String.fromCharCode(92)).join('/')+'/';
if(!dir.includes('/111439 '))throw new Error('pasta errada '+dir);
if((e.runs||[]).some(r=>r.status==='rodando'))throw new Error('em andamento');
const cores=['Bege','Cinza','Grafite','Mostarda','Off White','Pistache','Terra','Verde'];
for(const c of cores)fs.accessSync(`prev_${c}.jpg`);
const novos=[];
for(const c of cores){const rel=`_novas/${c.replace(' ','-')}_ambiente_sala_v1.jpg`;fs.copyFileSync(`prev_${c}.jpg`,dir+rel,fs.constants.COPYFILE_EXCL);novos.push({rel,tipo:'ambiente',cor:c})}
const rels=new Set(novos.map(x=>x.rel)),cruas=['_novas/Grafite_ambiente_2k_r9Ryj8_v1.png','_novas/GrafiteBase_ambiente_2k_ugJL4o_v1.png'];
await post({escolhas:{...(e.escolhas||{}),'Bege|ambiente':novos[0].rel.slice(7)},coresOrigem:{...(e.coresOrigem||{}),'Bege|ambiente':novos[0].rel},final:{itens:[...e.final.itens.filter(i=>i.tipo!=='ambiente'),...novos],removidos:[...new Set([...(e.final.removidos||[]).filter(x=>!rels.has(x)),...cruas])]}});
await post({etapas:Object.fromEntries(['fotos','ident','fundo','cores','detalhes','ambiente','final'].map(k=>[k,'aprovado']))});
await new Promise(s=>setTimeout(s,3000));
const q=(await j()).estado,c={},t={};for(const i of q.final.itens){c[i.cor]=(c[i.cor]||0)+1;t[i.tipo]=(t[i.tipo]||0)+1}
console.log(q.final.itens.length,JSON.stringify(c),JSON.stringify(t),JSON.stringify(q.etapas));
