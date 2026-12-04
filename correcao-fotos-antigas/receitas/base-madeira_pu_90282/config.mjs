const A='http://localhost:3700/api/produto/';
const s=(await (await fetch(A+'marisa-31')).json()).estado;
const d=s.detalhes;delete d.porCor;delete d.porCorFonte;
d.studio.lupas[1].title='Madeira fixa castanho';
for(const k of ['texto','texto_editado'])d[k]=d[k].replace('2. Base: X industrial','2. Base: Madeira fixa castanho');
const o=(await (await fetch(A+'marisa-28')).json()).estado;
console.log('90003 lupas',o.detalhes.studio.lupas.map(l=>l.title),o.detalhes.texto_editado);
const ident={...s.ident,base:'Base de madeira fixa castanho'};
console.log((await fetch(A+'marisa-11/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({ident,detalhes:d})})).status);
