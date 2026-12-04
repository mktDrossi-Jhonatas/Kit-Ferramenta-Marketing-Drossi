import fs from 'fs';
const api='http://localhost:3700/api/produto/marisa-27';
const get=async()=>(await(await fetch(api)).json()).estado;
const fotos=Object.fromEntries(['frente45','costas45'].map(t=>[t,'_novas/'+fs.readFileSync(`saida_${t}.txt`,'utf8').split('/_novas/')[1]]));
fs.writeFileSync('fontes.json',JSON.stringify(fotos));
for(const [t,foto] of Object.entries(fotos).filter(([t])=>t==='costas45')){const r=await fetch(api+'/mascara/gerar',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({foto})});console.log(t,r.status,await r.text());
 for(let i=0;i<100;i++){await new Promise(z=>setTimeout(z,3000));const m=(await get()).mascaras?.[foto];if(m&&m.status!=='gerando'){console.log(JSON.stringify(m));break}}
 const x=await fetch(api+'/mascara?foto='+encodeURIComponent(foto));fs.writeFileSync(`m_${t}_orig.png`,Buffer.from(await x.arrayBuffer()));}
