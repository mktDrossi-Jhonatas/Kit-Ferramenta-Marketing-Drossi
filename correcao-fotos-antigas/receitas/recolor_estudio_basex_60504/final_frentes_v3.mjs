// troca as 7 frentes da 60464 pelas corrigidas (arquivos novos; as antigas ficam na pasta e em removidos)
import fs from 'fs';
const api='http://localhost:3700/api/produto/marisa-43';
const h={connection:'close'};
const get=async()=>(await(await fetch(api,{headers:h})).json()).estado;
const b='W:/2026/Dmov/Correções de Fotos/Marisa/';const dir=b+fs.readdirSync(b).find(n=>n.startsWith('60464 '))+'/';
const PV='C:/Users/USER/Desktop/Projeto/Kit-Ferramenta-Marketing-Drossi/correcao-fotos-antigas/receitas/recolor_estudio_basex_60504/previas_frente_kit_v3/';
const e=await get();
if((e.runs||[]).some(r=>r.status==='rodando'))throw new Error('em andamento');
const fr=e.final.itens.filter(i=>i.tipo==='frente45');
if(e.final.itens.length!==21||fr.length!==7)throw new Error('final diferente: '+e.final.itens.length);
const troca={};
for(const i of fr){
  const k=i.cor.replace(' ','-'),ext=k==='Bege'?'png':'jpg';
  const n=`_novas/${k}_frente45_base-corrigida_v3.${ext}`;
  fs.copyFileSync(`${PV}${k}_frente45_v3.${ext}`,dir+n,fs.constants.COPYFILE_EXCL);
  troca[i.rel]=n;
}
const itens=e.final.itens.map(i=>troca[i.rel]?{...i,rel:troca[i.rel]}:i);
const bg=itens.find(i=>i.tipo==='frente45'&&i.cor==='Bege').rel;
const escolhas={...e.escolhas,'Bege|frente':bg.slice(7)};
for(const k of Object.keys(escolhas))if(/\|frente/.test(k)&&troca['_novas/'+escolhas[k]])escolhas[k]=troca['_novas/'+escolhas[k]].slice(7);
const r=await fetch(api+'/estado',{method:'POST',headers:{...h,'Content-Type':'application/json'},body:JSON.stringify({
  escolhas,coresOrigem:{...e.coresOrigem,'Bege|frente45':bg},
  final:{...e.final,itens,removidos:[...new Set([...e.final.removidos,...Object.keys(troca)])]}})});
console.log(r.status,(await r.text()).slice(0,200));
const f=await get();console.log(f.final.itens.length,JSON.stringify(f.escolhas),JSON.stringify(f.coresOrigem));
console.log(f.final.itens.filter(i=>i.tipo==='frente45').map(i=>i.rel).join('\n'));
