// salva a Bege aprovada (frente e costas) em _novas da 91467 e poe na final; nunca sobrescreve
import fs from 'fs';
const M='W:/2026/Dmov/Correções de Fotos/Marisa';const N=M+'/'+fs.readdirSync(M).find(x=>x.startsWith('91467 '))+'/_novas';
fs.mkdirSync(N,{recursive:true});
const A='http://localhost:3700/api/produto/marisa-31';
const itens=[];
for(const t of ['frente45','costas45']){const n=`Bege_${t}_base-x_v1.png`;fs.copyFileSync(`previas/Bege_${t}.png`,N+'/'+n,fs.constants.COPYFILE_EXCL);itens.push({rel:'_novas/'+n,tipo:t,cor:'Bege'})}
const e=(await (await fetch(A)).json()).estado;
const f=e.final||{itens:[],removidos:[]};
const final={...f,itens:[...(f.itens||[]),...itens],removidos:f.removidos||[]};
const r=await fetch(A+'/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({final})});
console.log(r.status,JSON.stringify((await (await fetch(A)).json()).estado.final));
