// tira da final as copias repetidas (Whisky/Nozes _v2) que o reaproveitamento automatico trouxe; os arquivos ficam na pasta
const A='http://localhost:3700/api/produto/marisa-33';
const f=(await (await fetch(A)).json()).estado.final;
const rep=f.itens.filter(i=>/_(Whisky|Nozes)_v2\./.test(i.rel));
await fetch(A+'/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({final:{...f,itens:f.itens.filter(i=>!rep.includes(i)),removidos:[...(f.removidos||[]),...rep.map(i=>i.rel)]}})});
const e=(await (await fetch(A)).json()).estado.final;const p={};for(const i of e.itens)p[i.tipo]=(p[i.tipo]||0)+1;console.log(e.itens.length,p,e.removidos.length);
