// mascara local (gratis) da poltrona na sala
import fs from 'fs';
const API='http://localhost:3700/api/produto/marisa-14';
const foto='_novas/Whisky2_ambiente_2k_xNZUwR_v1.png';
const r=await fetch(API+'/mascara/gerar',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({foto})});console.log(r.status,(await r.text()).slice(0,200));
for(let k=0;k<150;k++){const m=await fetch(API+'/mascara?foto='+encodeURIComponent(foto));if(m.ok&&/image/.test(m.headers.get('content-type'))){fs.writeFileSync('m_amb_orig.png',Buffer.from(await m.arrayBuffer()));console.log('ok');break}await new Promise(s=>setTimeout(s,3000))}
