const A='http://localhost:3700/api/produto/';
const d=(await (await fetch(A+'marisa-14')).json()).estado.detalhes;
for(const k of ['texto','texto_editado'])d[k]=d[k].replace('2. Base: Industrial','2. Base: X industrial');
const ident={tipo:'Poltrona',modelo:'Marisa',base:'Base X industrial dourada',tecido:'Sintético PU'};
const r=await fetch(A+'marisa-31/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({ident,detalhes:d})});
console.log(r.status,d.texto,Object.keys(d));
