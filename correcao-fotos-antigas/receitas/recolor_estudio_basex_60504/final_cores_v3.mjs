// poe as 6 cores aprovadas (frentes _v2 do app, costas v3 corrigidas) na final da 60464; so adiciona arquivos novos
import fs from 'fs';
const api='http://localhost:3700/api/produto/marisa-43';
const get=async()=>(await(await fetch(api)).json()).estado;
const b='W:/2026/Dmov/Correções de Fotos/Marisa/';const dir=b+fs.readdirSync(b).find(n=>n.startsWith('60464 '))+'/';
const R='C:/Users/USER/Desktop/Projeto/Kit-Ferramenta-Marketing-Drossi/correcao-fotos-antigas/receitas/recolor_estudio_basex_60504/';
const rec=JSON.parse(fs.readFileSync(R+'rec.json'));
const e=await get();
if((e.runs||[]).some(r=>r.status==='rodando'))throw new Error('em andamento');
if(e.final.itens.length!==2)throw new Error('final diferente do esperado: '+e.final.itens.length);
const cores=['Azul Marinho','Cinza','Grafite','Marrom','Marrom Rato','Preto'];
const novos=[];
for(const c of cores){
  const f=rec[c+'|frente45'];if(!fs.existsSync(dir+f))throw new Error('falta '+f);
  const k=c.replace(' ','-'),n=`_novas/${k}_costas45_base-corrigida_v3.jpg`;
  fs.copyFileSync(`${R}previas_costas_v3/${k}_costas45_v3.jpg`,dir+n,fs.constants.COPYFILE_EXCL);
  novos.push({rel:f,tipo:'frente45',cor:c},{rel:n,tipo:'costas45',cor:c});
}
const todos=[...e.final.itens,...novos];
const itens=[...todos.filter(i=>i.tipo==='frente45'),...todos.filter(i=>i.tipo==='costas45')];
const usados=new Set(itens.map(i=>i.rel));
const r=await fetch(api+'/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({final:{...e.final,itens,removidos:e.final.removidos.filter(x=>!usados.has(x))}})});
console.log(r.status,(await r.text()).slice(0,200));
const f=await get();console.log(f.final.itens.map(i=>i.tipo+' '+i.cor+' '+i.rel).join('\n'));
