// detalhes/ident a partir da 90893 (mesma base alta)
const A='http://localhost:3700/api/produto/';
const s=(await (await fetch(A+'marisa-7')).json()).estado;
const d=s.detalhes;delete d.porCor;delete d.porCorFonte;
console.log(d.texto_editado);
console.log((await fetch(A+'marisa-12/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({ident:{...s.ident,tipo:'Poltrona'},detalhes:d})})).status);
