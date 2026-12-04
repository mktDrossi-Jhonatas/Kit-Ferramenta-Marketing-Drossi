// 90889: salva frente/costas/kit em _novas + final; nunca sobrescreve
import fs from 'fs';
const M='W:/2026/Dmov/Correções de Fotos/Marisa';const D=M+'/'+fs.readdirSync(M).find(x=>x.startsWith('90889 '));
const A='http://localhost:3700/api/produto/marisa-12';
const itens=[];
for(const c of ['Bege','Whisky','Camel','Nozes','Branco','Preto','Verde'])for(const [src,t] of [['frente45','frente45'],['costas45','costas45'],['kit2','kit']]){
 const n=`${c}_${src}_pe-ferro-alta_v1.jpg`;fs.copyFileSync(`previas/${c}_${src}.jpg`,D+'/_novas/'+n,fs.constants.COPYFILE_EXCL);itens.push({rel:'_novas/'+n,tipo:t,cor:c})}
const f=(await (await fetch(A)).json()).estado.final||{};
console.log('antes',JSON.stringify(f).slice(0,300));
const r=await fetch(A+'/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({final:{...f,itens:[...(f.itens||[]),...itens],removidos:f.removidos||[]}})});
console.log(r.status,(await (await fetch(A)).json()).estado.final.itens.length);
