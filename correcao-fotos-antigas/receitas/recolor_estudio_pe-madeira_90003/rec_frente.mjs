// refaz so a frente (6 cores) com a mascara corrigida da travessa
import fs from 'fs';
const api='http://localhost:3700/api/produto/marisa-28';
const j=async()=>await(await fetch(api)).json();
const post=async(r,b,raw)=>{const x=await fetch(api+r,{method:'POST',headers:raw?{}:{'Content-Type':'application/json'},body:raw?b:JSON.stringify(b)});const t=await x.text();if(!x.ok)throw new Error(r+' '+x.status+' '+t);return t};
let e=(await j()).estado;
if(e.runs.some(r=>r.status==='rodando'))throw new Error('em andamento');
const antigos=new Set(e.runs.map(r=>r.runId));
const foto='_novas/Bege_frente45_2k_xN9FfD_banco_v2.jpg';
const cores=[['Azul Marinho','Azul'],['Cinza','Cinza'],['Grafite','Grafite'],['Marrom','Marrom'],['Marrom Rato','Marrom rato'],['Preto','Preto']].map(([cor,banco])=>({cor,banco}));
await post('/mascara/salvar?foto='+encodeURIComponent(foto),fs.readFileSync('m_frente45_suave.png'),true);
await post('/mascara/aprovar',{foto,aprovar:true});
await post('/recolor',{foto,alvo:'frente45',tecido:'Suede',base:'PRETO',cores});
for(let i=0;i<180;i++){await new Promise(z=>setTimeout(z,3000));e=(await j()).estado;if(!e.runs.some(r=>r.status==='rodando'))break}
const novos=e.runs.filter(r=>!antigos.has(r.runId));
for(const r of novos)console.log(r.cor,r.alvo,r.status,r.arquivos?.[0],r.erro||'');
if(novos.length!==6||novos.some(r=>r.status!=='pronto'))throw new Error('recolor incompleto');
const R=JSON.parse(fs.readFileSync('rec.json'));const velhos=[];
for(const r of novos){const k=r.cor+'|frente45';velhos.push(R[k]);R[k]='_novas/'+r.arquivos[0]}
fs.writeFileSync('rec.json',JSON.stringify(R));
const rels=[...velhos,...novos.map(r=>'_novas/'+r.arquivos[0]),foto,'_novas/Bege_frente45_2k_xN9FfD_banco_v1.jpg'];
await post('/estado',{coresOrigem:{...(e.coresOrigem||{}),'Bege|frente45':foto},final:{itens:(e.final?.itens||[]).filter(i=>!rels.includes(i.rel)),removidos:[...new Set([...(e.final?.removidos||[]),...rels])]}});
for(const r of e.runs)if(velhos.includes('_novas/'+r.arquivos?.[0]))await post('/estado',{descartar:{runId:r.runId}});
console.log('final',(await j()).estado.final.itens.length);
