// recolor local (gratis) a partir do Bege; tira os resultados da final ate o usuario aprovar
import fs from 'fs';
const API='http://localhost:3700/api/produto/marisa-13';
const get=async()=>await(await fetch(API)).json();
const post=async(r,b,raw)=>{const x=await fetch(API+r,{method:'POST',headers:raw?{}:{'Content-Type':'application/json'},body:raw?b:JSON.stringify(b)});const t=await x.text();if(!x.ok)throw new Error(r+' '+x.status+' '+t);return t};
if((await get()).estado.runs.some(r=>r.status==='rodando')||fs.existsSync('rec.json'))throw new Error('ja rodando/feito');
const F=JSON.parse(fs.readFileSync('fontes.json')),cores=['Branco','Preto','Verde','Whisky'],ids=new Set();
for(const [t,foto] of Object.entries(F)){
 await post('/mascara/salvar?foto='+encodeURIComponent(foto),fs.readFileSync(`m_${t}_suave.png`),true);
 await post('/mascara/aprovar',{foto,aprovar:true});
 const antes=new Set((await get()).estado.runs.map(r=>r.runId));
 console.log(await post('/recolor',{foto,alvo:t,tecido:'Corano',base:'PRETO',cores:cores.map(c=>({cor:c,banco:c}))}));
 for(let i=0;i<200;i++){await new Promise(z=>setTimeout(z,3000));const e=(await get()).estado;const n=e.runs.filter(r=>!antes.has(r.runId));if(n.length>=cores.length&&!n.some(r=>r.status==='rodando')){n.forEach(r=>ids.add(r.runId));break}}
}
const e=(await get()).estado,R={};
for(const r of e.runs)if(ids.has(r.runId)){console.log(r.cor,r.alvo,r.status,r.arquivos?.[0],r.erro||'');R[r.cor+'|'+r.alvo]='_novas/'+r.arquivos[0]}
fs.writeFileSync('rec.json',JSON.stringify(R,null,1));
const todos=new Set(Object.values(R));
await post('/estado',{final:{itens:(e.final?.itens||[]).filter(i=>!todos.has(i.rel)),removidos:[...new Set([...(e.final?.removidos||[]),...todos])]}});
console.log('final',(await get()).estado.final?.itens.length);
