// poe as 6 cores aprovadas (frente e costas) na producao final
import fs from 'fs';
const api='http://localhost:3700/api/produto/marisa-13';
const j=async()=>await(await fetch(api)).json();
const post=async(b)=>{const r=await fetch(api+'/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)});if(!r.ok)throw new Error(r.status+' '+await r.text())};
const p=await j(),e=p.estado,dir=p.dados.pasta.split(String.fromCharCode(92)).join('/')+'/';
if((e.runs||[]).some(r=>r.status==='rodando'))throw new Error('em andamento');
const rd=(f)=>JSON.parse(fs.readFileSync(f)),F=rd('fontes.json'),R=rd('rec.json'),W=rd('whisky/fontes.json'),RW=rd('whisky/rec.json'),K=rd('camel.json');
const novos=[];
for(const c of ['Bege','Branco','Preto','Verde','Whisky','Camel'])for(const t of ['frente45','costas45']){
 let rel;if(c==='Bege')rel=F[t];else if(c==='Branco')rel=R[c+'|'+t];else if(c==='Whisky')rel=W[t];else if(c==='Camel'){rel='_novas/'+K[c+'|'+t];if(!fs.existsSync(dir+rel))fs.copyFileSync('prev_'+K[c+'|'+t],dir+rel,fs.constants.COPYFILE_EXCL)}else rel=RW[c+'|'+t];
 if(!fs.existsSync(dir+rel))throw new Error('falta '+rel);novos.push({rel,tipo:t,cor:c})}
const rels=new Set(novos.map(x=>x.rel)),esc={...(e.escolhas||{})};for(const x of novos)esc[x.cor+'|'+(x.tipo==='frente45'?'frente':'costas')]=x.rel.slice(7);
const ori={...(e.coresOrigem||{}),'Bege|frente45':F.frente45,'Bege|costas45':F.costas45};
await post({escolhas:esc,coresOrigem:ori,final:{itens:novos,removidos:(e.final?.removidos||[]).filter(x=>!rels.has(x))}});
await new Promise(s=>setTimeout(s,2000));
const q=(await j()).estado;console.log('final',q.final.itens.length);for(const i of q.final.itens)console.log(i.tipo,i.cor,i.rel);console.log(JSON.stringify(q.etapas),JSON.stringify(q.ident));
