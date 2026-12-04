// kits de 2 da 60504 (local, sem credito), um por cor; ficam fora da final ate a aprovacao
const api='http://localhost:3700/api/produto/marisa-15';
const get=async()=>(await(await fetch(api)).json()).estado;
let e=await get();
if((e.runs||[]).some(r=>r.alvo==='kit'))throw new Error('ja existem kits');
const fr=e.final.itens.filter(i=>i.tipo==='frente45');
if(fr.length!==7)throw new Error('frentes: '+fr.length);
for(const i of fr){const r=await fetch(api+'/kit',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({foto:i.rel,kits:[2],cor:i.cor})});const t=await r.text();console.log(i.cor,r.status,t.slice(0,160));if(!r.ok)process.exit(1)}
for(let k=0;k<50;k++){await new Promise(z=>setTimeout(z,3000));e=await get();if(!e.runs.some(r=>r.status==='rodando'))break}
const ks=e.runs.filter(r=>r.alvo==='kit');
for(const r of ks)console.log(r.cor,r.status,r.disp,r.arquivos,r.erro||'');
const rels=ks.flatMap(r=>(r.arquivos||[]).map(a=>'_novas/'+a));
const r=await fetch(api+'/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({final:{...e.final,itens:e.final.itens.filter(i=>!rels.includes(i.rel)),removidos:[...new Set([...(e.final.removidos||[]),...rels])]}})});
e=await get();console.log(r.status,'final',e.final.itens.length,'removidos',e.final.removidos.length);
