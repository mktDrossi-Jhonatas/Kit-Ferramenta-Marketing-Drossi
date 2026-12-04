const A='http://localhost:3700/api/produto/';
const s=(await (await fetch(A+'marisa-31')).json()).estado;
const d=s.detalhes;delete d.porCor;delete d.porCorFonte;
const ident={...s.ident,base:'Base X industrial preta'};
console.log((await fetch(A+'marisa-10/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({ident,detalhes:d})})).status,d.studio.lupas.map(l=>l.title));
