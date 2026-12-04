// troca Preto, Verde e Camel pelas versoes sem sobra de cor no canto do encosto
import fs from 'fs';
const api='http://localhost:3700/api/produto/marisa-13';
const j=async()=>await(await fetch(api)).json();
const post=async(b)=>{const r=await fetch(api+'/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)});if(!r.ok)throw new Error(r.status+' '+await r.text())};
const p=await j(),e=p.estado,dir=p.dados.pasta.split(String.fromCharCode(92)).join('/')+'/';
if(e.runs.some(r=>r.status==='rodando'))throw new Error('em andamento');
const rd=(f)=>JSON.parse(fs.readFileSync(f)),RW=rd('whisky/rec.json'),K=rd('camel.json'),velhos=[],novos=new Set(),esc={...(e.escolhas||{})};
const itens=e.final.itens.map(i=>{if(i.tipo==='detalhe'||!['Preto','Verde','Camel'].includes(i.cor))return i;let rel;
 if(i.cor==='Camel'){rel='_novas/'+K[i.cor+'|'+i.tipo];if(!fs.existsSync(dir+rel))fs.copyFileSync('prev_'+K[i.cor+'|'+i.tipo],dir+rel,fs.constants.COPYFILE_EXCL)}else rel=RW[i.cor+'|'+i.tipo];
 if(!fs.existsSync(dir+rel))throw new Error('falta '+rel);velhos.push(i.rel);novos.add(rel);esc[i.cor+'|'+(i.tipo==='frente45'?'frente':'costas')]=rel.slice(7);return{...i,rel}});
if(velhos.length!==6)throw new Error('esperava 6, achei '+velhos.length);
await post({escolhas:esc,final:{itens,removidos:[...new Set([...(e.final.removidos||[]).filter(x=>!novos.has(x)),...velhos])]}});
const q=(await j()).estado;console.log('final',q.final.itens.length);for(const i of q.final.itens)console.log(i.tipo,i.cor,i.rel);
