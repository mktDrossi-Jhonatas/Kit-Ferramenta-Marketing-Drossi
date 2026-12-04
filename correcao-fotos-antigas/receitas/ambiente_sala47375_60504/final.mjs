// poe os 7 ambientes aprovados da 60504 na final e aprova as etapas (croqui fica para o fim)
import fs from 'fs';
const h={connection:'close'};
const api='http://localhost:3700/api/produto/marisa-15';
const j=async()=>await(await fetch(api,{headers:h})).json();
const post=async(b)=>{const r=await fetch(api+'/estado',{method:'POST',headers:{...h,'Content-Type':'application/json'},body:JSON.stringify(b)});if(!r.ok)throw new Error(r.status+' '+await r.text())};
const p=await j(),e=p.estado,dir=p.dados.pasta.split(String.fromCharCode(92)).join('/')+'/';
if(!dir.includes('/60504 '))throw new Error('pasta errada '+dir);
if((e.runs||[]).some(r=>r.status==='rodando'))throw new Error('em andamento');
if(e.final.itens.length!==28)throw new Error('final '+e.final.itens.length);
const aqui=new URL('./previas/',import.meta.url);
const cores=['Bege','Azul Marinho','Cinza','Grafite','Marrom','Marrom Rato','Preto'],novos=[];
for(const c of cores){const k=c.replace(' ','-'),rel=`_novas/${k}_ambiente_base-x_v1.jpg`;fs.copyFileSync(new URL(`${k}_ambiente_base-x_v1.jpg`,aqui),dir+rel,fs.constants.COPYFILE_EXCL);novos.push({rel,tipo:'ambiente',cor:c})}
const crua='_novas/Grafite_ambiente_base-x_2k_r92l5h_v1.png';
await post({escolhas:Object.fromEntries(novos.map(n=>[n.cor+'|ambiente',n.rel.slice(7)])),coresOrigem:{'Bege|ambiente':novos[0].rel},
 ident:{tipo:'Kit',modelo:'Marisa',base:'Base X industrial dourada',tecido:'Suede',qtd:'2',comp:''},
 final:{...e.final,itens:[...e.final.itens,...novos],removidos:[...new Set([...(e.final.removidos||[]),crua])]}});
await post({etapas:Object.fromEntries(['fotos','ident','fundo','cores','detalhes','ambiente','final'].map(k=>[k,'aprovado']))});
await new Promise(s=>setTimeout(s,4000));
const q=(await j()).estado,c={},t={};for(const i of q.final.itens){c[i.cor]=(c[i.cor]||0)+1;t[i.tipo]=(t[i.tipo]||0)+1}
console.log(q.final.itens.length,JSON.stringify(c),JSON.stringify(t),JSON.stringify(q.etapas),JSON.stringify(q.ident));
console.log('ausentes',q.final.itens.filter(i=>!fs.existsSync(dir+i.rel)).length,'repetidos',q.final.itens.length-new Set(q.final.itens.map(i=>i.rel)).size,'reaproveitados',Object.keys(q.reaproveitados||{}).length);
const a=(await(await fetch('http://localhost:3700/api/produto/marisa-43',{headers:h})).json()).estado;console.log('60464',a.final.itens.length,JSON.stringify(a.etapas||null));
