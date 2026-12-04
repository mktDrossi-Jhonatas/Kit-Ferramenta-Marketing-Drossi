// uso: node salvar.mjs frente45,costas45|ambiente Cor1,Cor2  -> _novas + final; nunca sobrescreve
import fs from 'fs';
const M='W:/2026/Dmov/Correções de Fotos/Marisa';const D=M+'/'+fs.readdirSync(M).find(x=>x.startsWith('90282 '));
fs.mkdirSync(D+'/_novas',{recursive:true});
const A='http://localhost:3700/api/produto/marisa-11';
const itens=[];
for(const c of process.argv[3].split(','))for(const t of process.argv[2].split(',')){const n=`${c}_${t}_base-madeira_v1.jpg`;fs.copyFileSync(`previas/${c}_${t}.jpg`,D+'/_novas/'+n,fs.constants.COPYFILE_EXCL);itens.push({rel:'_novas/'+n,tipo:t,cor:c})}
const f=(await (await fetch(A)).json()).estado.final||{itens:[],removidos:[]};
const r=await fetch(A+'/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({final:{...f,itens:[...(f.itens||[]),...itens],removidos:f.removidos||[]}})});
console.log(r.status,(await (await fetch(A)).json()).estado.final.itens.length);
