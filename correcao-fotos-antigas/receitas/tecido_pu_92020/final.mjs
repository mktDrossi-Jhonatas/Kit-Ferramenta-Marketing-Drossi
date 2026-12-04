// poe as cores aprovadas (frente e costas, Nozes = Whisky) na producao final
import fs from 'fs';
const api='http://localhost:3700/api/produto/marisa-14';
const j=async()=>await(await fetch(api)).json();
const post=async(b)=>{const r=await fetch(api+'/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)});if(!r.ok)throw new Error(r.status+' '+await r.text())};
const p=await j(),e=p.estado,dir=p.dados.pasta.split(String.fromCharCode(92)).join('/')+'/';
if((e.runs||[]).some(r=>r.status==='rodando'))throw new Error('em andamento');
const rd=(f)=>JSON.parse(fs.readFileSync(f)),F=rd('fontes.json'),R=rd('rec.json'),W=rd('whisky/fontes.json'),RW=rd('whisky/rec.json'),K=rd('camel.json'),novos=[];
for(const c of ['Bege','Branco','Preto','Verde','Whisky','Camel','Nozes'])for(const t of ['frente45','costas45']){
 let rel,de;
 if(c==='Bege')rel=F[t];else if(c==='Branco')rel=R[c+'|'+t];else if(c==='Whisky')rel=W[t];
 else if(c==='Camel'){rel='_novas/'+K[c+'|'+t];de='prev_'+K[c+'|'+t]}else if(c==='Nozes'){rel=`_novas/Nozes_${t}_whisky_v1.png`;de=dir+W[t]}else rel=RW[c+'|'+t];
 if(de&&!fs.existsSync(dir+rel))fs.copyFileSync(de,dir+rel,fs.constants.COPYFILE_EXCL);
 if(!fs.existsSync(dir+rel))throw new Error('falta '+rel);novos.push({rel,tipo:t,cor:c})}
const rels=new Set(novos.map(x=>x.rel)),esc={...(e.escolhas||{})};for(const x of novos)esc[x.cor+'|'+(x.tipo==='frente45'?'frente':'costas')]=x.rel.slice(7);
await post({escolhas:esc,coresOrigem:{...(e.coresOrigem||{}),'Bege|frente45':F.frente45,'Bege|costas45':F.costas45},final:{itens:novos,removidos:[...new Set([...(e.final?.removidos||[]).filter(x=>!rels.has(x)),'_novas/Whisky_costas45_aberto_run143ja1_1_v1.png'])]},ident:{tipo:'Poltrona',modelo:'Marisa',base:'Base industrial',tecido:'Sintético PU'}});
console.log('final',(await j()).estado.final.itens.length);
