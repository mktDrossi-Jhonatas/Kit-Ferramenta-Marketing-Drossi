const A='http://localhost:3700/api/produto/marisa-31';
const d=(await (await fetch(A)).json()).estado.detalhes;delete d.porCor;delete d.porCorFonte;
console.log((await fetch(A+'/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({detalhes:d})})).status);
