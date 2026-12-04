const A='http://localhost:3700/api/produto/marisa-31';
const d=(await (await fetch(A)).json()).estado.detalhes;d.studio.lupas[1].title='X industrial';
console.log((await fetch(A+'/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({detalhes:d})})).status);
