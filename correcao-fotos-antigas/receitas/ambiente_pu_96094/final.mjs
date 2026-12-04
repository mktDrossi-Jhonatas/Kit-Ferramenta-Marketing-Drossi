import fs from 'fs';
const M='W:/2026/Dmov/Correções de Fotos/Marisa';const D=M+'/'+fs.readdirSync(M).find(x=>x.startsWith('96094 '));
const A='http://localhost:3700/api/produto/marisa-5';
const post=async b=>(await fetch(A+'/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)})).status;
const itens=[];
for(const c of ['Bege','Whisky','Camel','Nozes','Branco','Preto','Verde']){const n=`${c}_ambiente_pe-ferro_v1.jpg`;fs.copyFileSync(`previas/${c}_ambiente.jpg`,D+'/_novas/'+n,fs.constants.COPYFILE_EXCL);itens.push({rel:'_novas/'+n,tipo:'ambiente',cor:c})}
const f=(await (await fetch(A)).json()).estado.final;
console.log(await post({final:{...f,itens:[...f.itens,...itens]}}));
const etapas={};for(const k of ['fotos','ident','fundo','cores','detalhes','ambiente','final'])etapas[k]='aprovado';
console.log(await post({etapas}));
const e=(await (await fetch(A)).json()).estado;
const por={};for(const i of e.final.itens)por[i.tipo]=(por[i.tipo]||0)+1;
console.log(e.final.itens.length,por,e.etapas,'faltando:',e.final.itens.filter(i=>!fs.existsSync(D+'/'+i.rel)).map(i=>i.rel));
