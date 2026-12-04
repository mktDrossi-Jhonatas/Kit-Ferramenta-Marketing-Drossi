import fs from 'fs';
const API='http://localhost:3700/api/produto/marisa-13';
const F={frente45:'_novas/Bege_frente45_aberto_runJn0SNi_1_v1.png',costas45:'_novas/Bege_costas45_aberto_run85rdKs_1_v1.png'};
fs.writeFileSync('fontes.json',JSON.stringify(F));
for(const [t,foto] of Object.entries(F)){
 const r=await fetch(API+'/mascara/gerar',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({foto})});console.log(t,r.status,(await r.text()).slice(0,300));
 let ok=false;for(let k=0;k<100&&!ok;k++){const m=await fetch(API+'/mascara?foto='+encodeURIComponent(foto));if(m.ok&&/image/.test(m.headers.get('content-type'))){fs.writeFileSync(`m_${t}_orig.png`,Buffer.from(await m.arrayBuffer()));ok=true}else await new Promise(s=>setTimeout(s,3000))}
 console.log(t,'mascara',ok)}
