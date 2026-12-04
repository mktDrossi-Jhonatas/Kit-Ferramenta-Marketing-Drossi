const api='http://localhost:3700/api/produto/marisa-35';
const et=Object.fromEntries(['fotos','ident','fundo','cores','detalhes','ambiente','final'].map(k=>[k,'aprovado']));
const r=await fetch(api+'/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({etapas:et})});
await new Promise(s=>setTimeout(s,3000));
const e=(await(await fetch(api)).json()).estado;const c={};for(const i of e.final.itens)c[i.cor]=(c[i.cor]||0)+1;
console.log(r.status,JSON.stringify(e.etapas),e.final.itens.length,JSON.stringify(c));
