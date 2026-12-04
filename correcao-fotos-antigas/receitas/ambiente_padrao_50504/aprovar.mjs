// 50504: marca as etapas como aprovadas, menos croqui (fica para o final de tudo)
const api='http://localhost:3700/api/produto/marisa-29';
const get=async()=>(await(await fetch(api)).json()).estado;
const e=await get();
if(e.runs.some(r=>r.status==='rodando'))throw new Error('em andamento');
const etapas={...(e.etapas||{})};for(const k of['fotos','ident','fundo','cores','detalhes','ambiente','final'])etapas[k]='aprovado';
const r=await fetch(api+'/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({etapas})});
if(!r.ok)throw new Error(r.status+' '+await r.text());
const q=await get();console.log(JSON.stringify(q.etapas),'final',q.final.itens.length);
