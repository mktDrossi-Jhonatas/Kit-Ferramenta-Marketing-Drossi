import fs from 'fs';
const api='http://localhost:3700/api/produto/marisa-35';
const j=async()=>await(await fetch(api)).json();
const post=async(b)=>{const r=await fetch(api+'/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)});if(!r.ok)throw new Error(r.status+' '+await r.text())};
const p=await j(),e=p.estado,dir=p.dados.pasta.split(String.fromCharCode(92)).join('/')+'/';
if((e.runs||[]).some(r=>r.status==='rodando'))throw new Error('em andamento');
const rd=(f)=>JSON.parse(fs.readFileSync(f)),F=rd('fontes.json'),R=rd('rec.json'),AC=rd('ajc.json');
const novos=[],velhos=[];
for(const c of ['Bege','Cinza','Grafite','Mostarda','Off White','Pistache','Terra','Verde'])for(const t of ['frente45','costas45']){
 let rel=c==='Bege'?F[t]:R[c+'|'+t];
 if(AC[c]&&t==='costas45'){velhos.push(rel);rel=rel.replace(/_v1\.jpg$/,'_v2.jpg');fs.copyFileSync(AC[c],dir+rel,fs.constants.COPYFILE_EXCL)}
 if(!fs.existsSync(dir+rel))throw new Error('falta '+rel);novos.push({rel,tipo:t,cor:c})}
const rels=new Set(novos.map(x=>x.rel)),esc={...(e.escolhas||{})};for(const x of novos)esc[x.cor+'|'+(x.tipo==='frente45'?'frente':'costas')]=x.rel.slice(7);
await post({escolhas:esc,final:{itens:novos,removidos:[...new Set([...(e.final.removidos||[]).filter(x=>!rels.has(x)),...velhos])]}});
for(const r of e.runs||[])if(velhos.includes('_novas/'+r.arquivos?.[0]))await post({descartar:{runId:r.runId}});
console.log('final',(await j()).estado.final.itens.length);
