// 50504: poe os 7 ambientes aprovados na producao final (antes dos kits), com arquivos novos
import fs from 'fs';
const api='http://localhost:3700/api/produto/marisa-29';
const j=async()=>await(await fetch(api)).json();
const p=await j(),e=p.estado,dir=p.dados.pasta.split(String.fromCharCode(92)).join('/')+'/';
if(e.runs.some(r=>r.status==='rodando'))throw new Error('em andamento');
if(e.final.itens.some(i=>i.tipo==='ambiente'))throw new Error('ja ha ambiente na final');
fs.writeFileSync('estado_antes_ambiente.json',JSON.stringify({final:e.final,escolhas:e.escolhas||null,coresOrigem:e.coresOrigem||null,etapas:e.etapas},null,1),{flag:'wx'});
const novos=['Bege','Azul Marinho','Marrom','Preto','Grafite','Cinza','Marrom Rato'].map(cor=>{const n=cor.split(' ').join('-'),rel=`_novas/${n}_ambiente_sala_v1.jpg`;
 fs.copyFileSync(`ambF/${n}.jpg`,dir+rel,fs.constants.COPYFILE_EXCL);return{rel,tipo:'ambiente',cor}});
const itens=[...e.final.itens.filter(i=>i.tipo!=='kit'),...novos,...e.final.itens.filter(i=>i.tipo==='kit')];
const r=await fetch(api+'/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({final:{itens,removidos:e.final.removidos||[]}})});
if(!r.ok)throw new Error(r.status+' '+await r.text());
await new Promise(s=>setTimeout(s,3000));
const q=(await j()).estado,f=q.final.itens,c={};for(const i of f)c[i.tipo]=(c[i.tipo]||0)+1;
console.log(f.length,JSON.stringify(c),'\netapas',JSON.stringify(q.etapas));
console.log('identicos',f.filter(i=>i.tipo==='ambiente').filter(i=>fs.readFileSync(dir+i.rel).equals(fs.readFileSync('ambF/'+i.cor.split(' ').join('-')+'.jpg'))).length);
