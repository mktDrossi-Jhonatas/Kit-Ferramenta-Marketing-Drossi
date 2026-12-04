import fs from 'fs';
const M='W:/2026/Dmov/Correções de Fotos/Marisa';const D=M+'/'+fs.readdirSync(M).find(x=>x.startsWith('91380 '));
const A='http://localhost:3700/api/produto/marisa-10';
const etapas={};for(const k of ['fotos','ident','fundo','cores','detalhes','ambiente','final'])etapas[k]='aprovado';
console.log((await fetch(A+'/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({etapas})})).status);
const e=(await (await fetch(A)).json()).estado;const p={};for(const i of e.final.itens)p[i.tipo]=(p[i.tipo]||0)+1;
console.log(e.final.itens.length,p,Object.keys(e.etapas).join(),'faltando',e.final.itens.filter(i=>!fs.existsSync(D+'/'+i.rel)).length,'runs',e.runs?.length);
