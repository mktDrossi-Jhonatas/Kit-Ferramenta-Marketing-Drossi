import fs from 'fs';
const api='http://localhost:3700/api/produto/marisa-24';
const get=async()=>(await(await fetch(api)).json()).estado;
const foto='_novas/'+fs.readFileSync('sala_mestre.txt','utf8').split('/_novas/')[1];
let e=await get(); if(e.runs?.some(r=>r.status==='rodando')||Object.values(e.mascaras||{}).some(m=>m.status==='gerando'))throw new Error('em andamento');
if(e.mascaras?.[foto])throw new Error('já há máscara');
const x0=await fetch(api+'/mascara/magnific',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({foto,confirmo:true,refazer:true,dois_k:true})});console.log(x0.status,await x0.text());if(!x0.ok)process.exit(1);
for(let i=0;i<180;i++){await new Promise(z=>setTimeout(z,3000));const m=(await get()).mascaras?.[foto];if(m&&m.status!=='gerando'){console.log(JSON.stringify(m));break}}
const x=await fetch(api+'/mascara?foto='+encodeURIComponent(foto));fs.writeFileSync('m_amb_orig.png',Buffer.from(await x.arrayBuffer()));console.log(x.status,'final',(await get()).final.itens.length,foto);
