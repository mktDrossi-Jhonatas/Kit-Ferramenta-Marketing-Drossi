// salva frente e costas da 96036 em _novas + final, e configura os detalhes a partir da 96094. Nunca sobrescreve.
import fs from 'fs';
const M='W:/2026/Dmov/Correções de Fotos/Marisa';const D=M+'/'+fs.readdirSync(M).find(x=>x.startsWith('96036 '));
fs.mkdirSync(D+'/_novas',{recursive:true});
const get=async id=>(await (await fetch('http://localhost:3700/api/produto/'+id)).json()).estado;
const A='http://localhost:3700/api/produto/marisa-32/estado';
const post=async b=>(await fetch(A,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)})).status;
const antes=(await get('marisa-32')).final;console.log('final antes',antes?.itens?.length||0);
const itens=[];
for(const c of ['Bege','Whisky','Camel','Nozes','Branco','Preto','Verde'])for(const t of ['frente45','costas45']){
 const n=`${c}_${t}_pe-dourado_v1.jpg`;fs.copyFileSync(`final_previas/${c}_${t}.jpg`,D+'/_novas/'+n,fs.constants.COPYFILE_EXCL);itens.push({rel:'_novas/'+n,tipo:t,cor:c})}
const s=await get('marisa-5');const d=s.detalhes;delete d.porCor;delete d.porCorFonte;
for(const l of d.studio.lupas)if(l.kind==='base')l.title='Pés de aço dourado';
for(const k of ['texto','texto_editado'])d[k]=d[k].replace('2. Base: Pés de aço preto','2. Base: Pés de aço dourado');
console.log(d.texto_editado);
console.log(await post({final:{...(antes||{}),itens:[...(antes?.itens||[]),...itens]},detalhes:d,ident:{...s.ident,base:'Pé de aço dourado'}}));
console.log((await get('marisa-32')).final.itens.length);
