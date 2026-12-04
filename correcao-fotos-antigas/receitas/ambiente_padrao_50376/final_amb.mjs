import fs from 'fs';
const api='http://localhost:3700/api/produto/marisa-24';
const j=async()=>await(await fetch(api)).json();
const p=await j(),e=p.estado,dir=p.dados.pasta.split(String.fromCharCode(92)).join('/')+'/';
if(e.runs.some(r=>r.status==='rodando'))throw new Error('em andamento');
const novos=[];
for(const c of ['Azul Marinho','Cinza','Grafite','Marrom','Marrom Rato','Preto']){const n=c.split(' ').join('-');const rel=`_novas/${n}_ambiente_sala_v1.jpg`;
 fs.copyFileSync(`ambF/${n}.jpg`,dir+rel,fs.constants.COPYFILE_EXCL);novos.push({rel,tipo:'ambiente',cor:c})}
const r=await fetch(api+'/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({final:{itens:[...e.final.itens.filter(i=>i.tipo!=='ambiente'),...novos],removidos:e.final.removidos||[]}})});console.log(r.status);
const f=(await j()).estado.final;const c={};for(const i of f.itens)c[i.tipo]=(c[i.tipo]||0)+1;console.log(f.itens.length,JSON.stringify(c));
