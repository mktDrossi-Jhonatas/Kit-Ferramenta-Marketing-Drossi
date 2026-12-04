// salva o conjunto 90901, tira as copias _v2 repetidas da final (sem apagar arquivo) e grava identificacao. Nunca sobrescreve.
import fs from 'fs';
const aqui=decodeURIComponent(new URL('.',import.meta.url).pathname.slice(1));
const M='W:/2026/Dmov/Correções de Fotos/Marisa';const D=M+'/'+fs.readdirSync(M).find(x=>x.startsWith('90901 '));
const A='http://localhost:3700/api/produto/marisa-30';
const get=async()=>(await (await fetch(A)).json()).estado;
const post=async b=>(await fetch(A+'/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)})).status;
fs.mkdirSync(D+'/_novas',{recursive:true});
const kits=[];
for(const c of ['Bege','Whisky','Camel','Nozes','Branco','Preto','Verde']){const n=`${c}_conjunto_pe-ferro-alta_v1.jpg`;fs.copyFileSync(aqui+'previas/'+c+'_conjunto.jpg',D+'/_novas/'+n,fs.constants.COPYFILE_EXCL);kits.push({rel:'_novas/'+n,tipo:'kit',cor:c})}
const f=(await get()).final;
const rep=f.itens.filter(i=>/_v2\.(jpg|png)$/.test(i.rel)&&f.itens.some(o=>o.rel===i.rel.replace('_v2.','_v1.')));
console.log('repetidas',rep.length);
const itens=[...f.itens.filter(i=>!rep.includes(i)),...kits];
console.log(await post({final:{...f,itens,removidos:[...(f.removidos||[]),...rep.map(i=>i.rel)]}}));
console.log(await post({ident:{tipo:'Kit',modelo:'Marisa',base:'Base industrial',tecido:'Sintético PU',qtd:'1',comp:''}}));
const e=await get();const p={};for(const i of e.final.itens)p[i.tipo]=(p[i.tipo]||0)+1;
console.log(e.final.itens.length,p,'faltando',e.final.itens.filter(i=>!fs.existsSync(D+'/'+i.rel)).map(i=>i.rel));
