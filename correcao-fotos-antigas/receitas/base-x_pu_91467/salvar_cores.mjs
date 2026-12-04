import fs from 'fs';
const M='W:/2026/Dmov/Correções de Fotos/Marisa';const N=M+'/'+fs.readdirSync(M).find(x=>x.startsWith('91467 '))+'/_novas';
const A='http://localhost:3700/api/produto/marisa-31';
const itens=[];
for(const c of ['Whisky','Camel','Nozes','Branco','Preto','Verde'])for(const t of ['frente45','costas45']){const n=`${c}_${t}_base-x_v1.jpg`;fs.copyFileSync(`previas/${c}_${t}.jpg`,N+'/'+n,fs.constants.COPYFILE_EXCL);itens.push({rel:'_novas/'+n,tipo:t,cor:c})}
const f=(await (await fetch(A)).json()).estado.final;
const r=await fetch(A+'/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({final:{...f,itens:[...f.itens,...itens]}})});
console.log(r.status,(await (await fetch(A)).json()).estado.final.itens.length);
for(const i of ['marisa-31','marisa-14','marisa-43']){const e=(await (await fetch('http://localhost:3700/api/produto/'+i)).json()).estado;console.log(i,JSON.stringify({ident:e.ident,detalhes:e.detalhes,etapas:e.etapas,coresOrigem:e.coresOrigem}).slice(0,1500))}
