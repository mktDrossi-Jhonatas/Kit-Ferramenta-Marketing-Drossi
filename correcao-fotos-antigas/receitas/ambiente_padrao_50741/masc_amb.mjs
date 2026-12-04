import fs from 'fs';
const api='http://localhost:3700/api/produto/marisa-26';
const get=async()=>(await(await fetch(api)).json()).estado;
const post=async(r,b)=>{const x=await fetch(api+r,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)});const t=await x.text();if(!x.ok)throw new Error(r+' '+x.status+' '+t);return t};
const foto='_novas/'+fs.readFileSync('sala_mestre.txt','utf8').split('/_novas/')[1];
let e=await get(); if(e.runs?.some(r=>r.status==='rodando')||Object.values(e.mascaras||{}).some(m=>m.status==='gerando'))throw new Error('em andamento');
if(e.mascaras?.[foto])throw new Error('já há máscara');
// deixa a sala visível no cartão Ambiente (etapa Cores) sem entrar na produção final
await post('/estado',{escolhas:{...(e.escolhas||{}),'Bege|ambiente':foto.slice(7)},coresOrigem:{...(e.coresOrigem||{}),'Bege|ambiente':foto},final:{itens:e.final.itens,removidos:[...new Set([...(e.final.removidos||[]),foto])]}});
console.log(await post('/mascara/magnific',{foto,confirmo:true,refazer:true,dois_k:true}));
for(let i=0;i<180;i++){await new Promise(z=>setTimeout(z,3000));const m=(await get()).mascaras?.[foto];if(m&&m.status!=='gerando'){console.log(JSON.stringify(m));break}}
const x=await fetch(api+'/mascara?foto='+encodeURIComponent(foto));fs.writeFileSync('m_amb_orig.png',Buffer.from(await x.arrayBuffer()));console.log(x.status,'final',(await get()).final.itens.length);
