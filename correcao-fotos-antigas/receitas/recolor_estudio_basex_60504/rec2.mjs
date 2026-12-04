import fs from 'fs';
const api='http://localhost:3700/api/produto/marisa-43';
const get=async()=>(await(await fetch(api)).json()).estado;
const post=async(r,b,raw)=>{const x=await fetch(api+r,{method:'POST',headers:raw?{}:{'Content-Type':'application/json'},body:raw?b:JSON.stringify(b)});const t=await x.text();if(!x.ok)throw new Error(r+' '+x.status+' '+t);return t};
let e=await get(); const velhos=e.runs.slice();if(velhos.some(r=>r.status==='rodando'))throw new Error('em andamento');
const cores=[['Azul Marinho','Azul'],['Cinza','Cinza'],['Grafite','Grafite'],['Marrom','Marrom'],['Marrom Rato','Marrom rato'],['Preto','Preto']].map(([cor,banco])=>({cor,banco}));
const F=JSON.parse(fs.readFileSync('fontes.json'));
for(const [t,foto] of Object.entries(F)){
 await post('/mascara/salvar?foto='+encodeURIComponent(foto),fs.readFileSync(`m_${t}_suave.png`),true);
 await post('/mascara/aprovar',{foto,aprovar:true});
 await post('/recolor',{foto,alvo:t,tecido:'Suede',base:'PRETO',cores});}
for(let i=0;i<180;i++){await new Promise(z=>setTimeout(z,3000));e=await get();if(!e.runs.some(r=>r.status==='rodando'))break}
e.runs=e.runs.filter(r=>!velhos.some(v=>v.runId===r.runId));for(const r of e.runs)console.log(r.cor,r.alvo,r.status,r.arquivos?.[0],(r.checagens||[]).filter(c=>c[0]!=='ok').map(c=>c[1]).join('; '),r.erro||'');
const rec=e.runs.flatMap(r=>(r.arquivos||[]).map(a=>'_novas/'+a)),bege=Object.values(F);
fs.writeFileSync('rec.json',JSON.stringify(Object.fromEntries(e.runs.map(r=>[r.cor+'|'+r.alvo,'_novas/'+r.arquivos?.[0]])),null,1));
// cores fora da produção final até a aprovação; o Bege aprovado continua
await post('/estado',{coresOrigem:{'Bege|frente45':F.frente45,'Bege|costas45':F.costas45},final:{itens:(e.final?.itens||[]).filter(i=>!rec.includes(i.rel)),removidos:[...new Set([...(e.final?.removidos||[]),...rec])]}});
console.log('final',(await get()).final.itens.length);
for(const r of velhos)await post('/estado',{descartar:{runId:r.runId}});
