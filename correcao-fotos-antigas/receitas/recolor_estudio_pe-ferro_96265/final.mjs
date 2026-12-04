import fs from 'fs';
const api='http://localhost:3700/api/produto/marisa-23';
const j=async()=>await(await fetch(api)).json();
const post=async(b)=>{const r=await fetch(api+'/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)});if(!r.ok)throw new Error(r.status+' '+await r.text())};
const p=await j(),e=p.estado,dir=p.dados.pasta.split(String.fromCharCode(92)).join('/')+'/';
if(e.runs.some(r=>r.status==='rodando'))throw new Error('em andamento');
const F=JSON.parse(fs.readFileSync('fontes.json')),R=JSON.parse(fs.readFileSync('rec.json')),A=JSON.parse(fs.readFileSync('ajc.json'));
const ordem=['Bege','Azul Marinho','Cinza','Grafite','Marrom','Marrom Rato','Preto'],novos=[],velhos=[];
for(const c of ordem)for(const t of ['frente45','costas45']){let rel=c==='Bege'?F[t]:R[c+'|'+t];
 if(c!=='Bege'&&t==='costas45'){velhos.push(rel);rel=rel.replace(/_v1\.jpg$/,'_v2.jpg');fs.copyFileSync(A[c],dir+rel,fs.constants.COPYFILE_EXCL)}
 if(!fs.existsSync(dir+rel))throw new Error('falta '+rel);novos.push({rel,tipo:t,cor:c})}
const rels=new Set(novos.map(x=>x.rel)),esc={};for(const x of novos)if(x.cor!=='Bege')esc[x.cor+'|'+(x.tipo==='frente45'?'frente':'costas')]=x.rel.slice(7);
await post({escolhas:esc,final:{itens:novos,removidos:[...new Set([...(e.final.removidos||[]).filter(x=>!rels.has(x)),...velhos])]}});
for(const r of e.runs)if(r.alvo==='costas45'&&velhos.includes('_novas/'+r.arquivos?.[0]))await post({descartar:{runId:r.runId}});
const f=(await j()).estado.final;console.log('final',f.itens.length,JSON.stringify(f.itens.map(i=>i.rel)));
