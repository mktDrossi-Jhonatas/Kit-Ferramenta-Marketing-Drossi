// uso: node salvar.mjs kit|ambiente  -> previas/<Cor>_<kit2|ambiente_kit>  para _novas + final; nunca sobrescreve
import fs from 'fs';
const M='W:/2026/Dmov/Correções de Fotos/Marisa';const D=M+'/'+fs.readdirSync(M).find(x=>x.startsWith('90289 '));
fs.mkdirSync(D+'/_novas',{recursive:true});
const A='http://localhost:3700/api/produto/marisa-33';const t=process.argv[2];
const itens=[];
for(const c of ['Bege','Whisky','Camel','Nozes','Branco','Preto','Verde']){const n=`${c}_${t==='kit'?'kit2':'ambiente_kit'}_base-madeira_v1.jpg`;fs.copyFileSync('previas/'+n,D+'/_novas/'+n,fs.constants.COPYFILE_EXCL);itens.push({rel:'_novas/'+n,tipo:t,cor:c})}
const f=(await (await fetch(A)).json()).estado.final;
const r=await fetch(A+'/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({final:{...f,itens:[...f.itens,...itens]}})});
console.log(r.status,(await (await fetch(A)).json()).estado.final.itens.length);
