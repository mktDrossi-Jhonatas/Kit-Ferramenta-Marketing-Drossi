// poe a frente Bege aprovada na producao final da 60464 (marisa-43)
const api='http://localhost:3700/api/produto/marisa-43';
const j=async()=>await(await fetch(api)).json();
const p=await j(),e=p.estado||{};
if((e.runs||[]).some(r=>r.status==='rodando'))throw new Error('em andamento');
const rel='_novas/Bege_frente45_2k_WmElXz_v2.png';
const r=await fetch(api+'/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({escolhas:{...(e.escolhas||{}),'Bege|frente':rel.slice(7)},final:{itens:[...(e.final?.itens||[]),{rel,tipo:'frente45',cor:'Bege'}],removidos:[...(e.final?.removidos||[]),'_novas/Bege_frente45_2k_WmElXz_v1.png']},ident:{tipo:'Poltrona',modelo:'Marisa',base:'Base X industrial dourada',tecido:'Suede'}})});
if(!r.ok)throw new Error(r.status+' '+await r.text());
console.log(JSON.stringify((await j()).estado.final));
