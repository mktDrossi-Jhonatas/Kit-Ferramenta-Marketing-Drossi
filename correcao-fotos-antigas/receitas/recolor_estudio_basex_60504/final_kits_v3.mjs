// poe os 7 kits v2 aprovados na final da 60504 e confere as duas finais
import fs from 'fs';
import crypto from 'crypto';
const h={connection:'close'};
const get=async id=>(await(await fetch('http://localhost:3700/api/produto/'+id,{headers:h})).json()).estado;
const b='W:/2026/Dmov/Correções de Fotos/Marisa/';const pasta=r=>b+fs.readdirSync(b).find(n=>n.startsWith(r+' '))+'/';
const dir=pasta('60504'),d43=pasta('60464');
const PV='C:/Users/USER/Desktop/Projeto/Kit-Ferramenta-Marketing-Drossi/correcao-fotos-antigas/receitas/recolor_estudio_basex_60504/previas_frente_kit_v3/';
const cores=['Bege','Azul Marinho','Cinza','Grafite','Marrom','Marrom Rato','Preto'];
let e=await get('marisa-15');
if((e.runs||[]).some(r=>r.status==='rodando'))throw new Error('em andamento');
console.log('antes',e.final.itens.length,e.final.itens.filter(i=>i.tipo==='kit').length);
if(e.final.itens.length!==21)throw new Error('final diferente');
const novos=cores.map(c=>{const k=c.replace(' ','-'),n=`_novas/${k}_kit2_sombra-suave_v2.jpg`;fs.copyFileSync(`${PV}${k}_kit2_v2.jpg`,dir+n,fs.constants.COPYFILE_EXCL);return{rel:n,tipo:'kit',cor:c}});
const ord={frente45:0,costas45:1,kit:2,ambiente:3,detalhe:4};
const itens=[...e.final.itens,...novos].map((i,x)=>[i,x]).sort((p,q)=>(ord[p[0].tipo]-ord[q[0].tipo])||(cores.indexOf(p[0].cor)-cores.indexOf(q[0].cor))||p[1]-q[1]).map(p=>p[0]);
const r=await fetch('http://localhost:3700/api/produto/marisa-15/estado',{method:'POST',headers:{...h,'Content-Type':'application/json'},body:JSON.stringify({escolhas:{...(e.escolhas||{}),...Object.fromEntries(novos.map(n=>[n.cor+'|kit',n.rel.slice(7)]))},final:{...e.final,itens}})});
console.log(r.status,(await r.text()).slice(0,120));
e=await get('marisa-15');const a=await get('marisa-43');
const md=f=>crypto.createHash('md5').update(fs.readFileSync(f)).digest('hex').slice(0,8);
for(const t of ['frente45','costas45','detalhe'])for(const c of cores){
  const x=a.final.itens.filter(i=>i.tipo===t&&i.cor===c),y=e.final.itens.filter(i=>i.tipo===t&&i.cor===c);
  const ok=x.length===1&&y.length===1&&md(d43+x[0].rel)===md(dir+y[0].rel);
  console.log(t,c,ok?'igual':'DIFERENTE',x.map(i=>i.rel).join(),'->',y.map(i=>i.rel).join());
}
console.log('60464',a.final.itens.length,'60504',e.final.itens.length,e.final.itens.map(i=>i.tipo).reduce((o,t)=>(o[t]=(o[t]||0)+1,o),{}));
console.log('arquivos ausentes',[...a.final.itens.map(i=>d43+i.rel),...e.final.itens.map(i=>dir+i.rel)].filter(f=>!fs.existsSync(f)).length);
console.log('detalhe fonte',JSON.stringify(a.detalhes.porCorFonte));
