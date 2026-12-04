// 50504: copia as 6 artes da poltrona da 50376 (Base "Industrial", mesma peca) e troca no mesmo lugar da final
import fs from 'fs';
const API='http://localhost:3700/api/produto/';
const get=async(id)=>await(await fetch(API+id)).json();
const dirDe=(j)=>j.dados.pasta.split(String.fromCharCode(92)).join('/')+'/';
const o=await get('marisa-24'),j=await get('marisa-29'),e=j.estado,od=o.estado.detalhes.pecas.poltrona,dir=dirDe(j),odir=dirDe(o);
if((e.runs||[]).some(r=>r.status==='rodando'))throw new Error('em andamento');
fs.writeFileSync('estado_antes_detalhes.json',JSON.stringify({final:e.final,detalhes:e.detalhes||null},null,1),{flag:'wx'});
const velhos=[],porCor={},porCorFonte={};
for(const [cor,rel] of Object.entries(od.porCor)){
 const fonte=od.porCorFonte[cor];
 // so vale se a frente usada na arte for byte a byte a mesma daqui
 if(!fs.readFileSync(odir+fonte).equals(fs.readFileSync(dir+fonte)))throw new Error('frente diferente '+cor);
 fs.copyFileSync(odir+rel,dir+rel,fs.constants.COPYFILE_EXCL);porCor[cor]=rel;porCorFonte[cor]=fonte;}
const itens=e.final.itens.map(i=>{if(i.tipo!=='detalhe'||i.comp!=='poltrona'||!porCor[i.cor])return i;velhos.push(i.rel);return{...i,rel:porCor[i.cor]}});
if(velhos.length!==6)throw new Error('esperava 6, achei '+velhos.length);
const {porCor:_a,porCorFonte:_b,...modelo}=od;
const d=e.detalhes||{};
const r=await fetch(API+'marisa-29/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({detalhes:{...d,pecas:{...(d.pecas||{}),poltrona:{...modelo,importadoDe:'50376',porCor,porCorFonte}}},final:{itens,removidos:[...new Set([...(e.final.removidos||[]),...velhos])]}})});
if(!r.ok)throw new Error(r.status+' '+await r.text());
await new Promise(s=>setTimeout(s,3000));
const q=(await get('marisa-29')).estado;
console.log('final',q.final.itens.length,'removidos',q.final.removidos.length);
console.log(q.final.itens.filter(i=>i.tipo==='detalhe'&&i.comp==='poltrona').map(i=>i.cor+': '+i.rel).join('\n'));
