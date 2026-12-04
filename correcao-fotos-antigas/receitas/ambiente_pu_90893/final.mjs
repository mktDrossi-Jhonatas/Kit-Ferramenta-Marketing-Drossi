// salva os 7 ambientes, poe na final e aprova as etapas (menos croqui); nunca sobrescreve
import fs from 'fs';
const M='W:/2026/Dmov/Correções de Fotos/Marisa';const D=M+'/'+fs.readdirSync(M).find(x=>x.startsWith('90893 '));
process.chdir(decodeURIComponent(new URL('.',import.meta.url).pathname.slice(1)));
const A='http://localhost:3700/api/produto/marisa-7';
const itens=['Bege','Whisky','Camel','Nozes','Branco','Preto','Verde'].map(c=>{const n=`${c}_ambiente_sala_v1.jpg`;fs.copyFileSync(`previas/${c}.jpg`,D+'/_novas/'+n,fs.constants.COPYFILE_EXCL);return{rel:'_novas/'+n,tipo:'ambiente',cor:c}});
let e=(await (await fetch(A)).json()).estado;
const post=b=>fetch(A+'/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)}).then(r=>r.status);
console.log(await post({final:{...e.final,itens:[...e.final.itens,...itens],removidos:e.final.removidos||[]}}));
// formato das etapas: o mesmo de um anuncio ja aprovado
const ref=(await (await fetch('http://localhost:3700/api/produto/marisa-13')).json()).estado.etapas;
const et={...(e.etapas||{})};for(const k of ['fotos','ident','fundo','cores','detalhes','ambiente','final'])if(ref[k]!==undefined)et[k]=ref[k];
console.log(JSON.stringify(ref).slice(0,300));
console.log(await post({etapas:et}));
e=(await (await fetch(A)).json()).estado;
const t={};for(const i of e.final.itens)t[i.tipo]=(t[i.tipo]||0)+1;
console.log(e.final.itens.length,t,Object.keys(e.etapas),e.final.itens.filter(i=>!fs.existsSync(D+'/'+i.rel)).length);
