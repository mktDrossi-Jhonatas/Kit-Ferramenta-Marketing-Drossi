// Nozes = Whisky (confirmado pelo usuario): copia frente, costas e detalhe
import fs from 'fs';
const api='http://localhost:3700/api/produto/marisa-13';
const j=async()=>await(await fetch(api)).json();
const post=async(b)=>{const r=await fetch(api+'/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)});if(!r.ok)throw new Error(r.status+' '+await r.text())};
const p=await j(),e=p.estado,dir=p.dados.pasta.split(String.fromCharCode(92)).join('/')+'/';
if(e.final.itens.some(i=>i.cor==='Nozes'))throw new Error('Nozes ja esta na final');
const nome={frente45:'_novas/Nozes_frente45_whisky_v1.png',costas45:'_novas/Nozes_costas45_whisky_v1.png',detalhe:'_final/detalhe_Nozes.png'},novos=[],esc={...(e.escolhas||{})};
for(const t in nome){const o=e.final.itens.find(i=>i.cor==='Whisky'&&i.tipo===t);fs.copyFileSync(dir+o.rel,dir+nome[t],fs.constants.COPYFILE_EXCL);novos.push({rel:nome[t],tipo:t,cor:'Nozes'});if(t!=='detalhe')esc['Nozes|'+(t==='frente45'?'frente':'costas')]=nome[t].slice(7)}
const d=e.detalhes||{},fonte=nome.frente45;
await post({escolhas:esc,final:{itens:[...e.final.itens,...novos],removidos:e.final.removidos||[]},detalhes:{...d,porCor:{...d.porCor,Nozes:nome.detalhe},porCorFonte:{...d.porCorFonte,Nozes:fonte}}});
const q=(await j()).estado;console.log('final',q.final.itens.length,JSON.stringify(q.detalhes.porCor));
