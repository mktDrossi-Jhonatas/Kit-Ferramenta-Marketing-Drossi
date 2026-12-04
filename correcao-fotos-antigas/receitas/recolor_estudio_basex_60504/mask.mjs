import fs from 'fs';
const api='http://localhost:3700/api/produto/marisa-43';
const get=async()=>(await(await fetch(api)).json());
const F={frente45:'_novas/Bege_frente45_2k_WmElXz_v2.png',costas45:'_novas/Bege_costas45v2_2k_LiGokw_v2.png'};
const e=(await get()).estado;
if(!e.final.itens.some(i=>i.tipo==='costas45')){
const r=await fetch(api+'/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({escolhas:{...e.escolhas,'Bege|costas':F.costas45.slice(7)},final:{itens:[...e.final.itens,{rel:F.costas45,tipo:'costas45',cor:'Bege'}],removidos:[...e.final.removidos,'_novas/Bege_costas45_2k_85j6RC_v1.png','_novas/Bege_costas45v2_2k_LiGokw_v1.png']}})});if(!r.ok)throw new Error(await r.text())}
fs.writeFileSync('fontes.json',JSON.stringify(F));
console.log('final',(await get()).estado.final.itens.map(i=>i.rel));
for(const foto of Object.values(F)){const r=await fetch(api+'/mascara/gerar',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({foto})});console.log(r.status,(await r.text()).slice(0,500))}
