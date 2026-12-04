// troca as costas nas origens (31037=elisa-2, 125066=elisa-20); o app atualiza quem reaproveita. depois repoe a ordem. guarda o estado anterior.
import fs from 'fs';
const API='http://localhost:3700/api/produto/';
const get=async(id)=>await(await fetch(API+id)).json();
const post=async(id,b)=>{const r=await fetch(API+id+'/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)});if(!r.ok)throw new Error(id+' '+r.status+' '+await r.text())};
const dormir=(ms)=>new Promise(s=>setTimeout(s,ms));
const dirDe=(j)=>j.dados.pasta.split(String.fromCharCode(92)).join('/')+'/';
const ORIG={'elisa-2':(c)=>c.replace(/ /g,'-')+'_costas45_abaixada_v1.png','elisa-20':(c)=>c+'_costas45_abaixada_'+(c==='Bege'?'v1':'v2')+'.png'};
const DEP=['elisa-25','elisa-10','elisa-34','elisa-37','elisa-70'];
const lerEstado=()=>{const e=JSON.parse(fs.readFileSync('../../data/estado.json','utf8'));return e.produtos||e};
const todos=[...Object.keys(ORIG),...DEP];
const antes=Object.fromEntries(todos.map(id=>{const s=lerEstado()[id];return[id,{final:s.final,escolhas:s.escolhas,etapas:s.etapas,reaproveitados:s.reaproveitados,coresOrigem:s.coresOrigem}]}));
for(const id of todos)if((lerEstado()[id].runs||[]).some(r=>r.status==='rodando'))throw new Error('em andamento '+id);
fs.writeFileSync('estado_antes_troca_origens.json',JSON.stringify(antes,null,1),{flag:'wx'});
const troca={}; // origem|relVelho -> origem|relNovo
for(const [id,nome] of Object.entries(ORIG)){
 const j=await get(id),e=j.estado,dir=dirDe(j),esc={},velhos=[],novos=new Set();
 const itens=e.final.itens.map(i=>{if(i.tipo!=='costas45'||/sofa/.test(i.rel))return i;const rel='_novas/'+nome(i.cor);if(!fs.existsSync(dir+rel))throw new Error('falta '+rel);
  velhos.push(i.rel);novos.add(rel);troca[id+'|'+i.rel]=id+'|'+rel;esc[i.cor+'|costas']=rel.slice(7);return{...i,rel}});
 if(velhos.length!==(id==='elisa-2'?7:3))throw new Error(id+' contagem '+velhos.length);
 await post(id,{escolhas:esc,final:{itens,removidos:[...new Set([...(e.final.removidos||[]).filter(x=>!novos.has(x)),...velhos])]}});
 console.log(id,'origem trocada',velhos.length);
}
// espera o app atualizar quem reaproveita (abrir o anuncio tambem sincroniza)
for(let k=0;k<20;k++){await dormir(3000);for(const d of DEP)await get(d);const E=lerEstado();
 if(DEP.every(d=>!Object.keys(E[d].reaproveitados||{}).some(x=>x in troca)&&Object.entries(antes[d].reaproveitados).every(([x])=>!(x in troca)||(E[d].reaproveitados||{})[troca[x]])))break;if(k===19)console.log('AVISO: sincronizacao incompleta')}
for(const d of DEP){
 const j=await get(d),e=j.estado,dir=dirDe(j),a=antes[d];
 const mapa={};for(const [x,rel] of Object.entries(a.reaproveitados))if(x in troca){const n=(e.reaproveitados||{})[troca[x]];if(n)mapa[rel]=n;else console.log(d,'SEM COPIA NOVA para',x)}
 const atual=new Map(e.final.itens.map(i=>[i.rel,i])),usados=new Set(),velhos=[],esc={};
 const itens=[];
 for(const i of a.final.itens){
  let rel=i.rel;
  if(mapa[rel])rel=mapa[rel];
  else if(d==='elisa-10'&&i.tipo==='costas45'&&/_costas45_recolor_rcmwe0_v1\.jpg$/.test(rel)){ // fotos proprias identicas as antigas
   const nov='_novas/'+ORIG['elisa-2'](i.cor);const origem=dirDe(await get('elisa-2'))+nov;if(!fs.existsSync(dir+nov))fs.copyFileSync(origem,dir+nov,fs.constants.COPYFILE_EXCL);
   velhos.push(rel);esc[i.cor+'|costas']=nov.slice(7);rel=nov;itens.push({...i,rel});usados.add(rel);continue}
  const it=atual.get(rel);if(it){itens.push(it);usados.add(rel)}else console.log(d,'item saiu:',i.rel)
 }
 const extras=e.final.itens.filter(i=>!usados.has(i.rel)&&!(d==='elisa-10'&&velhos.includes(i.rel)));
 for(const i of extras)console.log(d,'item a mais (do app):',i.tipo,i.cor,i.rel);
 itens.push(...extras);
 const b={final:{itens,removidos:[...new Set([...(e.final.removidos||[]),...velhos])]}};if(velhos.length)b.escolhas=esc;
 await post(d,b);
}
await dormir(4000);
for(const id of todos){const j=await get(id),f=j.estado.final.itens,a=antes[id];
 const c=f.filter(i=>i.tipo==='costas45'&&!/sofa/.test(i.rel));
 console.log(id,'final',a.final.itens.length,'->',f.length,'| costas poltrona',c.length,'| arquivos',[...new Set(c.map(i=>i.rel.split('/')[0]+(/abaixada/.test(i.rel)?' abaixada':/reuso/.test(i.rel)?' reuso':' ANTIGA?')))].join(', '),'| etapas mudaram',JSON.stringify(a.etapas)!==JSON.stringify(j.estado.etapas))}
