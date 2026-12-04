// 50504: troca a arte Bege da poltrona pela nova (aprovada)
import fs from 'fs';
const API='http://localhost:3700/api/produto/marisa-29';
const get=async()=>(await(await fetch(API)).json()).estado;
const e=await get(),d=e.detalhes,p=d.pecas.poltrona;
const novo='_final/detalhe_poltrona_Bege_2.png',fonte='_final/reuso37010_poltrona_frente45_Bege_v1.png',velho='_final/reuso37010_poltrona_detalhe_Bege_v1.png';
if((e.runs||[]).some(r=>r.status==='rodando'))throw new Error('em andamento');
let n=0;const itens=e.final.itens.map(i=>{if(i.rel!==velho)return i;n++;return{...i,rel:novo}});
if(n!==1)throw new Error('nao achei o velho');
fs.writeFileSync('estado_antes_detalhe_bege.json',JSON.stringify({final:e.final,detalhes:d},null,1),{flag:'wx'});
const r=await fetch(API+'/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({detalhes:{...d,pecas:{...d.pecas,poltrona:{...p,porCor:{...p.porCor,Bege:novo},porCorFonte:{...p.porCorFonte,Bege:fonte}}}},final:{itens,removidos:[...new Set([...(e.final.removidos||[]),velho])]}})});
if(!r.ok)throw new Error(r.status+' '+await r.text());
await new Promise(s=>setTimeout(s,3000));
const q=await get(),f=q.final.itens,c={};for(const i of f)c[i.tipo]=(c[i.tipo]||0)+1;
console.log('final',f.length,JSON.stringify(c),'\n'+f.filter(i=>i.tipo==='detalhe'&&i.comp==='poltrona').map(i=>i.cor+': '+i.rel).join('\n'),'\netapas',JSON.stringify(q.etapas));
