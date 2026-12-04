import fs from 'fs';
const api='http://localhost:3700/api/produto/marisa-23';
const get=async()=>(await(await fetch(api)).json()).estado;
const post=async(r,b,raw)=>{const x=await fetch(api+r,{method:'POST',headers:raw?{}:{'Content-Type':'application/json'},body:raw?b:JSON.stringify(b)});const t=await x.text();if(!x.ok)throw new Error(r+' '+x.status+' '+t);return t};
let e=await get(); if(e.runs?.length||fs.existsSync('rec.json'))throw new Error('já há runs');
const cores=[['Azul Marinho','Azul'],['Cinza','Cinza'],['Grafite','Grafite'],['Marrom','Marrom'],['Marrom Rato','Marrom rato'],['Preto','Preto']].map(([cor,banco])=>({cor,banco}));
const F=JSON.parse(fs.readFileSync('fontes.json'));const ids=[];
for(const [t,foto] of Object.entries(F)){
 await post('/mascara/salvar?foto='+encodeURIComponent(foto),fs.readFileSync(`m_${t}_suave.png`),true);
 await post('/mascara/aprovar',{foto,aprovar:true});
 ids.push(...JSON.parse(await post('/recolor',{foto,alvo:t,tecido:'Suede',base:'PRETO',cores})).runs);}
for(let i=0;i<180;i++){await new Promise(z=>setTimeout(z,3000));e=await get();if(!e.runs.some(r=>r.status==='rodando'))break}
for(const r of e.runs)console.log(r.cor,r.alvo,r.status,r.arquivos?.[0],r.de,(r.checagens||[]).filter(c=>c[0]!=='ok').map(c=>c[1]).join('; '),r.erro||'');
const rec=e.runs.flatMap(r=>(r.arquivos||[]).map(a=>'_novas/'+a)),bege=Object.values(F);
fs.writeFileSync('rec.json',JSON.stringify(Object.fromEntries(e.runs.map(r=>[r.cor+'|'+r.alvo,'_novas/'+r.arquivos?.[0]])),null,1));
// fora da produção final até a aprovação
await post('/estado',{coresOrigem:{'Bege|frente45':F.frente45,'Bege|costas45':F.costas45},final:{itens:(e.final?.itens||[]).filter(i=>!bege.includes(i.rel)&&!rec.includes(i.rel)),removidos:[...new Set([...(e.final?.removidos||[]),...rec,...bege])]}});
console.log('final',(await get()).final.itens.length);
