const A='http://localhost:3700/api/produto/';
const s=(await (await fetch(A+'marisa-13')).json()).estado;
const d=s.detalhes;delete d.porCor;delete d.porCorFonte;
console.log('antes',d.studio.lupas.map(l=>l.title));
d.studio.lupas[1].title='Madeira fixa castanho';
for(const k of ['texto','texto_editado'])d[k]=d[k].replace('2. Base: Industrial','2. Base: Madeira fixa castanho');
console.log(d.texto_editado,d.studio.lupas.map(l=>l.title));
const ident={...s.ident,base:'Base de madeira fixa castanho'};
console.log((await fetch(A+'marisa-34/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({ident,detalhes:d})})).status);
