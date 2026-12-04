import fs from 'fs';
const api='http://localhost:3700/api/produto/marisa-43';
const get=async()=>(await(await fetch(api)).json()).estado;
const b='W:/2026/Dmov/Correções de Fotos/Marisa/';const dir=b+fs.readdirSync(b).find(n=>n.startsWith('60464 '))+'/_novas/';
const velho='Bege_costas45v2_2k_LiGokw_v2.png',novo='Bege_costas45v2_2k_LiGokw_v3.png';
const e=await get();
if((e.runs||[]).some(r=>r.status==='rodando'))throw new Error('em andamento');
if(e.final.itens.length!==2||!e.final.itens.some(i=>i.rel==='_novas/'+velho))throw new Error('final diferente do esperado');
fs.copyFileSync(new URL('./Bege_costas_v3.png',import.meta.url),dir+novo,fs.constants.COPYFILE_EXCL);
const r=await fetch(api+'/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({
 escolhas:{...e.escolhas,'Bege|costas':novo},
 coresOrigem:{...e.coresOrigem,'Bege|costas45':'_novas/'+novo},
 final:{...e.final,itens:e.final.itens.map(i=>i.rel==='_novas/'+velho?{...i,rel:'_novas/'+novo}:i),removidos:[...new Set([...e.final.removidos,'_novas/'+velho])]}})});
console.log(r.status,(await r.text()).slice(0,200));
const f=await get();console.log(JSON.stringify([f.escolhas,f.coresOrigem,f.final.itens]));
console.log(fs.statSync(dir+velho).size,fs.statSync(dir+novo).size);
