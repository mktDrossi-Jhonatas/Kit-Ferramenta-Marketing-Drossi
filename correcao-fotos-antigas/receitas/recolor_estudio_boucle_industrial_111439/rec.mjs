// frente: 6 cores pelo app (gratis); tira da final ate o usuario aprovar
import fs from 'fs';
const API='http://localhost:3700/api/produto/marisa-36';
const get=async()=>await(await fetch(API)).json();
const post=async(r,b,raw)=>{const x=await fetch(API+r,{method:'POST',headers:raw?{}:{'Content-Type':'application/json'},body:raw?b:JSON.stringify(b)});const t=await x.text();if(!x.ok)throw new Error(r+' '+x.status+' '+t);return t};
let e=(await get()).estado;if((e.runs||[]).length||fs.existsSync('rec.json'))throw new Error('ja ha runs');
const foto=JSON.parse(fs.readFileSync('fontes.json')).frente45,cores=['Cinza','Grafite','Mostarda','Pistache','Terra','Verde'];
await post('/mascara/salvar?foto='+encodeURIComponent(foto),fs.readFileSync('m_frente45_suave.png'),true);
await post('/mascara/aprovar',{foto,aprovar:true});
await post('/recolor',{foto,alvo:'frente45',tecido:'Boucle',base:'PRETO',cores:cores.map(c=>({cor:c,banco:c}))});
for(let i=0;i<200;i++){await new Promise(z=>setTimeout(z,3000));e=(await get()).estado;if(e.runs.length>=cores.length&&!e.runs.some(r=>r.status==='rodando'))break}
const R={};for(const r of e.runs){console.log(r.cor,r.status,r.arquivos?.[0],r.erro||'');R[r.cor+'|frente45']='_novas/'+r.arquivos[0]}
fs.writeFileSync('rec.json',JSON.stringify(R,null,1));
const todos=new Set(Object.values(R));
await post('/estado',{final:{itens:(e.final?.itens||[]).filter(i=>!todos.has(i.rel)),removidos:[...new Set([...(e.final?.removidos||[]),...todos])]}});
console.log('final',(await get()).estado.final?.itens.length);
