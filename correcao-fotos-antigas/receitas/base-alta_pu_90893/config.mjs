// detalhes e identificacao: iguais aos da 92034 (namoradeira PU base industrial)
const A='http://localhost:3700/api/produto/';
const s=(await (await fetch(A+'marisa-13')).json()).estado;
const d=s.detalhes;delete d.porCor;delete d.porCorFonte;
console.log(d.texto_editado);
console.log((await fetch(A+'marisa-7/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({ident:s.ident,detalhes:d})})).status);
