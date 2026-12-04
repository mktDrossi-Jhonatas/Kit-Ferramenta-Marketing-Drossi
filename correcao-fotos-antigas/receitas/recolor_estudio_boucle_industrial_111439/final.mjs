// poe as 16 fotos aprovadas (frente e costas, 8 cores) na producao final
import fs from 'fs';
const api='http://localhost:3700/api/produto/marisa-36';
const j=async()=>await(await fetch(api)).json();
const post=async(b)=>{const r=await fetch(api+'/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)});if(!r.ok)throw new Error(r.status+' '+await r.text())};
const p=await j(),e=p.estado,dir=p.dados.pasta.split(String.fromCharCode(92)).join('/')+'/';
if((e.runs||[]).some(r=>r.status==='rodando'))throw new Error('em andamento');
const R=JSON.parse(fs.readFileSync('todas.json')),novos=[];
for(const c of ['Bege','Cinza','Grafite','Mostarda','Off White','Pistache','Terra','Verde'])for(const t of ['frente45','costas45']){const rel=R[c+'|'+t];if(!fs.existsSync(dir+rel))throw new Error('falta '+rel);novos.push({rel,tipo:t,cor:c})}
const rels=new Set(novos.map(x=>x.rel)),esc={...(e.escolhas||{})};for(const x of novos)esc[x.cor+'|'+(x.tipo==='frente45'?'frente':'costas')]=x.rel.slice(7);
const velhos=fs.readdirSync(dir+'_novas').map(f=>'_novas/'+f).filter(f=>/(frente45|costas45|_base_)/.test(f)&&!rels.has(f));
await post({escolhas:esc,coresOrigem:{...(e.coresOrigem||{}),'Bege|frente45':R['Bege|frente45'],'Bege|costas45':R['Bege|costas45']},final:{itens:novos,removidos:[...new Set([...(e.final?.removidos||[]).filter(x=>!rels.has(x)),...velhos])]},ident:{tipo:'Sofá',modelo:'Marisa',base:'Base industrial',tecido:'Bouclê'}});
console.log('final',(await j()).estado.final.itens.length,'fora',velhos.length);
