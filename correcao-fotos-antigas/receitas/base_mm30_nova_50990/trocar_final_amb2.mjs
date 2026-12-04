// troca os 7 ambientes da 50990 na producao final pelos alongados (poltrona descida, aprovado). guarda o estado anterior ao lado.
import fs from 'fs';
const api='http://localhost:3700/api/produto/marisa-27';
const j=async()=>await(await fetch(api)).json();
const p=await j(),e=p.estado,dir=p.dados.pasta.split(String.fromCharCode(92)).join('/')+'/';
if(e.runs.some(r=>r.status==='rodando'))throw new Error('em andamento');
fs.writeFileSync('estado_antes_troca_amb_descido.json',JSON.stringify({escolhas:e.escolhas,final:e.final,etapas:e.etapas,coresOrigem:e.coresOrigem},null,1),{flag:'wx'});
const esc={},velhos=[],novos=new Set();
const itens=e.final.itens.map(i=>{
 if(i.tipo!=='ambiente')return i;
 const rel='_novas/'+i.cor.replace(/ /g,'-')+'_ambiente_descido_v2.jpg';
 if(!fs.existsSync(dir+rel))throw new Error('falta '+rel);
 velhos.push(i.rel);novos.add(rel);esc[i.cor+'|ambiente']=rel.slice(7);return {...i,rel}});
if(velhos.length!==7)throw new Error('esperava 7, achei '+velhos.length);
const removidos=[...new Set([...(e.final.removidos||[]).filter(x=>!novos.has(x)),...velhos])];
const r=await fetch(api+'/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({escolhas:esc,coresOrigem:{...(e.coresOrigem||{}),'Bege|ambiente':'_novas/Bege_ambiente_descido_v2.jpg'},final:{itens,removidos}})});
if(!r.ok)throw new Error(r.status+' '+await r.text());
const d=(await j()).estado;
console.log('final',d.final.itens.length,'ambientes',d.final.itens.filter(i=>i.tipo==='ambiente').map(i=>i.rel.slice(7)).join(', '));
console.log('etapas',Object.values(d.etapas).join(','));
