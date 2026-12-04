import fs from 'fs';
const api='http://localhost:3700/api/produto/marisa-35';
const j=async()=>await(await fetch(api)).json();
const p=await j(),e=p.estado,dir=p.dados.pasta.split(String.fromCharCode(92)).join('/')+'/';
if(e.runs.some(r=>r.status==='rodando'))throw new Error('em andamento');
const novos=[];
for(const c of ['Bege','Cinza','Grafite','Mostarda','Off White','Pistache','Terra','Verde']){const n=c.split(' ').join('-');const rel=`_novas/${n}_ambiente_sala_v1.jpg`;
 fs.copyFileSync(`ambF/${n}.jpg`,dir+rel,fs.constants.COPYFILE_EXCL);novos.push({rel,tipo:'ambiente',cor:c})}
const rels=new Set(novos.map(x=>x.rel)),bege=novos[0].rel.slice(7);
const body={escolhas:{...(e.escolhas||{}),'Bege|ambiente':bege},coresOrigem:{...(e.coresOrigem||{}),'Bege|ambiente':novos[0].rel},final:{itens:[...e.final.itens.filter(i=>i.tipo!=='ambiente'),...novos],removidos:[...new Set([...(e.final.removidos||[]).filter(x=>!rels.has(x)),'_novas/Grafite_ambiente_sala_2k_j6Zqxl_v1.png','_novas/Bege_ambiente_bege_2k_DEHWb8_v1.png'])]}};
const r=await fetch(api+'/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});console.log(r.status);
const f=(await j()).estado.final;const c={};for(const i of f.itens)c[i.tipo]=(c[i.tipo]||0)+1;console.log(f.itens.length,JSON.stringify(c));
