const api='http://localhost:3700/api/produto/marisa-28';
const et=Object.fromEntries(['fotos','ident','fundo','cores','detalhes','ambiente','croqui','final'].map(k=>[k,'aprovado']));
const r=await fetch(api+'/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({etapas:et,ident:{tipo:'Poltrona',modelo:'Marisa',base:'Base de madeira fixa castanho',tecido:'Suede'}})});
const e=(await(await fetch(api)).json()).estado;console.log(r.status,JSON.stringify(e.etapas),JSON.stringify(e.ident),e.final.itens.length);
