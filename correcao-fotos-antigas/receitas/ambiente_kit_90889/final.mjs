// salva o ambiente do 90889, poe na final e marca etapas (menos croqui). Nunca sobrescreve.
import fs from 'fs';
const aqui=decodeURIComponent(new URL('.',import.meta.url).pathname.slice(1));
const M='W:/2026/Dmov/Correções de Fotos/Marisa';const D=M+'/'+fs.readdirSync(M).find(x=>x.startsWith('90889 '));
const A='http://localhost:3700/api/produto/marisa-12';
const get=async()=>(await (await fetch(A)).json()).estado;
const post=async b=>(await fetch(A+'/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)})).status;
const origem={Bege:'previas_v6/Bege',Whisky:'previas_v2/Whisky',Camel:'previas_v2/Camel',Nozes:'previas_v2/Whisky',Branco:'previas_v6/Branco',Preto:'previas_v2/Preto',Verde:'previas_v2/Verde'};
const itens=[];
for(const [c,o] of Object.entries(origem)){const n=`${c}_ambiente_kit_pe-ferro-alta_v1.jpg`;fs.copyFileSync(aqui+o+'.jpg',D+'/_novas/'+n,fs.constants.COPYFILE_EXCL);itens.push({rel:'_novas/'+n,tipo:'ambiente',cor:c})}
const f=(await get()).final;
console.log(await post({final:{...f,itens:[...f.itens,...itens]}}));
const etapas={...(await get()).etapas};for(const k of ['fotos','ident','fundo','cores','detalhes','ambiente','final'])etapas[k]='aprovado';
console.log(await post({etapas}));
const e=await get();const p={},cor={};for(const i of e.final.itens){p[i.tipo]=(p[i.tipo]||0)+1;cor[i.cor]=(cor[i.cor]||0)+1}
console.log(e.final.itens.length,p,cor,e.ident,e.etapas,'faltando',e.final.itens.filter(i=>!fs.existsSync(D+'/'+i.rel)).map(i=>i.rel));
