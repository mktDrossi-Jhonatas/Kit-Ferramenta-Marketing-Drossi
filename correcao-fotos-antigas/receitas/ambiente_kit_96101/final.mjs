// salva o ambiente do kit 96101, identificacao e etapas (menos croqui). Nunca sobrescreve.
import fs from 'fs';
const M='W:/2026/Dmov/Correções de Fotos/Marisa';const D=M+'/'+fs.readdirSync(M).find(x=>x.startsWith('96101 '));
const A='http://localhost:3700/api/produto/marisa-8';
const get=async id=>(await (await fetch('http://localhost:3700/api/produto/'+id)).json()).estado;
const post=async b=>(await fetch(A+'/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)})).status;
const itens=[];
for(const c of ['Bege','Whisky','Camel','Nozes','Branco','Preto','Verde']){const n=`${c}_ambiente_kit_pe-ferro_v1.jpg`;fs.copyFileSync('previas/'+n,D+'/_novas/'+n,fs.constants.COPYFILE_EXCL);itens.push({rel:'_novas/'+n,tipo:'ambiente',cor:c})}
const f=(await get('marisa-8')).final;
console.log(await post({final:{...f,itens:[...f.itens,...itens]}}));
// identificacao: mesma da poltrona avulsa; no kit 90289 ver o formato usado
const um=(await get('marisa-5')).ident,ref=(await get('marisa-33')).ident;
console.log('ref kit',ref);
const etapas={};for(const k of ['fotos','ident','fundo','cores','detalhes','ambiente','final'])etapas[k]='aprovado';
console.log(await post({ident:{...um,tipo:ref?.tipo??um.tipo},etapas}));
const e=await get('marisa-8');const p={};for(const i of e.final.itens)p[i.tipo]=(p[i.tipo]||0)+1;
console.log(e.final.itens.length,p,e.ident,e.etapas,'faltando',e.final.itens.filter(i=>!fs.existsSync(D+'/'+i.rel)).map(i=>i.rel));
