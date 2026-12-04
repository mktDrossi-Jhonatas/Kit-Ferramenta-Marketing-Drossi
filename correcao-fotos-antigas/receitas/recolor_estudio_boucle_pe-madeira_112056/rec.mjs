import fs from 'fs';
const API='http://localhost:3700/api/produto/';
const get=async(id)=>await(await fetch(API+id)).json();
const post=async(r,b,raw)=>{const x=await fetch(API+'marisa-35'+r,{method:'POST',headers:raw?{}:{'Content-Type':'application/json'},body:raw?b:JSON.stringify(b)});const t=await x.text();if(!x.ok)throw new Error(r+' '+x.status+' '+t);return t};
const dirDe=(j)=>j.dados.pasta.split(String.fromCharCode(92)).join('/')+'/';
const p=await get('marisa-35'),o=await get('elisa-50'),dir=dirDe(p);let e=p.estado;
if((e.runs||[]).length||fs.existsSync('rec.json'))throw new Error('já há runs');
const foto=JSON.parse(fs.readFileSync('fontes.json')).frente45;
const cores=['Cinza','Grafite','Mostarda','Pistache','Terra','Verde'];
const costas={};
for(const c of cores){const orig=o.estado.final.itens.find(i=>i.tipo==='costas45'&&i.cor===(c==='Pistache'?'Verde Pistache':c));
 const rel='_novas/'+c+'_costas45_elisa102820_v1.jpg';fs.copyFileSync(dirDe(o)+orig.rel,dir+rel,fs.constants.COPYFILE_EXCL);costas[c]=rel}
await post('/mascara/salvar?foto='+encodeURIComponent(foto),fs.readFileSync('m_frente45_suave.png'),true);
await post('/mascara/aprovar',{foto,aprovar:true});
await post('/recolor',{foto,alvo:'frente45',tecido:'Boucle',base:'PRETO',cores:cores.map(c=>({cor:c,banco:c}))});
for(let i=0;i<180;i++){await new Promise(z=>setTimeout(z,3000));e=(await get('marisa-35')).estado;if(!e.runs.some(r=>r.status==='rodando'))break}
for(const r of e.runs)console.log(r.cor,r.status,r.arquivos?.[0],r.erro||'');
const R={};for(const r of e.runs){R[r.cor+'|frente45']='_novas/'+r.arquivos[0]}for(const c of cores)R[c+'|costas45']=costas[c];
fs.writeFileSync('rec.json',JSON.stringify(R,null,1));
const todos=new Set(Object.values(R));
await post('/estado',{final:{itens:(e.final?.itens||[]).filter(i=>!todos.has(i.rel)),removidos:[...new Set([...(e.final?.removidos||[]),...todos])]}});
console.log('final',(await get('marisa-35')).estado.final.itens.length);
