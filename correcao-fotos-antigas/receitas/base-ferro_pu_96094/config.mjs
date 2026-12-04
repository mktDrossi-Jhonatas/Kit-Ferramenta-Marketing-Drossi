const A='http://localhost:3700/api/produto/';
const s=(await (await fetch(A+'marisa-10')).json()).estado;
const d=s.detalhes;delete d.porCor;delete d.porCorFonte;
const i=d.studio.lupas.findIndex(l=>l.title==='X industrial');
d.studio.lupas[i].title='Pés de aço preto';
for(const k of ['texto','texto_editado'])d[k]=d[k].replace('2. Base: X industrial','2. Base: Pés de aço preto');
console.log(d.texto_editado,d.studio.lupas);
const ident={...s.ident,base:'Pé de aço preto'};
console.log((await fetch(A+'marisa-5/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({ident,detalhes:d})})).status);
