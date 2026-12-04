import fs from 'fs';
const M='W:/2026/Dmov/Correções de Fotos/Marisa';const D=M+'/'+fs.readdirSync(M).find(x=>x.startsWith('90289 '));
const A='http://localhost:3700/api/produto/marisa-33';
const etapas={};for(const k of ['fotos','ident','fundo','cores','detalhes','ambiente','final'])etapas[k]='aprovado';
const e0=(await (await fetch(A)).json()).estado;
const body={etapas};
if(!e0.ident){const a=(await (await fetch('http://localhost:3700/api/produto/marisa-11')).json()).estado.ident;body.ident={...a};}
console.log((await fetch(A+'/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})).status);
const e=(await (await fetch(A)).json()).estado;const p={};for(const i of e.final.itens)p[i.tipo]=(p[i.tipo]||0)+1;
console.log(e.final.itens.length,p,Object.keys(e.etapas).join(),'faltando',e.final.itens.filter(i=>!fs.existsSync(D+'/'+i.rel)).length,e.ident);
