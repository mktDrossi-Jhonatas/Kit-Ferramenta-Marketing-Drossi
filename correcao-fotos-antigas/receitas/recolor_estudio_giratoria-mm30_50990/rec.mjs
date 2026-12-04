import fs from 'fs';
const api='http://localhost:3700/api/produto/marisa-27';
const j=async()=>await(await fetch(api)).json();
const post=async(r,b,raw)=>{const x=await fetch(api+r,{method:'POST',headers:raw?{}:{'Content-Type':'application/json'},body:raw?b:JSON.stringify(b)});const t=await x.text();if(!x.ok)throw new Error(r+' '+x.status+' '+t);return t};
const p=await j(),dir=p.dados.pasta.split(String.fromCharCode(92)).join('/')+'/';let e=p.estado;
if(e.runs?.length||fs.existsSync('rec.json'))throw new Error('já há runs');
const F={frente45:'_novas/Bege_frente45_2k_7zATcs_banco_v1.jpg',costas45:'_novas/Bege_costas45_2k_5O76QO_banco_v1.jpg'};
fs.copyFileSync('C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/m50990/costas_L78.jpg',dir+F.costas45,fs.constants.COPYFILE_EXCL);
fs.writeFileSync('fontes.json',JSON.stringify(F));
const cores=[['Azul Marinho','Azul'],['Cinza','Cinza'],['Grafite','Grafite'],['Marrom','Marrom'],['Marrom Rato','Marrom rato'],['Preto','Preto']].map(([cor,banco])=>({cor,banco}));
for(const [t,foto] of Object.entries(F)){
 await post('/mascara/salvar?foto='+encodeURIComponent(foto),fs.readFileSync(`m_${t}_suave.png`),true);
 await post('/mascara/aprovar',{foto,aprovar:true});
 await post('/recolor',{foto,alvo:t,tecido:'Suede',base:'PRETO',cores});}
for(let i=0;i<180;i++){await new Promise(z=>setTimeout(z,3000));e=(await j()).estado;if(!e.runs.some(r=>r.status==='rodando'))break}
for(const r of e.runs)console.log(r.cor,r.alvo,r.status,r.arquivos?.[0],r.de,r.erro||'');
const rec=e.runs.flatMap(r=>(r.arquivos||[]).map(a=>'_novas/'+a));
const todos=[...rec,...Object.values(F),'_novas/Bege_frente45_2k_7zATcs_v1.png','_novas/Bege_frente45_2k_7zATcs_bloco_v1.jpg','_novas/Bege_costas45_2k_5O76QO_v1.png','_novas/Bege_costas45_2k_5O76QO_lisa_v1.jpg'];
fs.writeFileSync('rec.json',JSON.stringify(Object.fromEntries(e.runs.map(r=>[r.cor+'|'+r.alvo,'_novas/'+r.arquivos?.[0]]))));
await post('/estado',{coresOrigem:{'Bege|frente45':F.frente45,'Bege|costas45':F.costas45},final:{itens:(e.final?.itens||[]).filter(i=>!todos.includes(i.rel)),removidos:[...new Set([...(e.final?.removidos||[]),...todos])]}});
console.log('final',(await j()).estado.final.itens.length);
