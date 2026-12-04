// 50504 (marisa-29): poe os 7 kits aprovados na producao final; Bege = versao com poltronas igualadas (v2, arquivo novo)
import fs from 'fs';
const api='http://localhost:3700/api/produto/marisa-29';
const get=async()=>await(await fetch(api)).json();
const j=await get(),e=j.estado,dir=j.dados.pasta.split(String.fromCharCode(92)).join('/')+'/';
if((e.runs||[]).some(r=>r.status==='rodando'))throw new Error('em andamento');
if(e.final.itens.some(i=>i.tipo==='kit'))throw new Error('ja ha kit na final');
const v1='_novas/Bege_kitmisto_misto-3_ktmwzb_v1.jpg',v2=v1.replace('_v1.','_v2.');
fs.writeFileSync('estado_antes_kits.json',JSON.stringify({final:e.final,escolhas:e.escolhas,etapas:e.etapas},null,1),{flag:'wx'});
fs.copyFileSync('Bege_kit_igualado_60.jpg',dir+v2,fs.constants.COPYFILE_EXCL);
const kits=['Bege','Azul Marinho','Marrom','Preto','Grafite','Cinza','Marrom Rato'].map(cor=>{const rel=cor==='Bege'?v2:'_novas/'+cor.replace(/ /g,'-')+'_kitmisto_misto-3_ktmwzb_v1.jpg';if(!fs.existsSync(dir+rel))throw new Error('falta '+rel);return{rel,tipo:'kit',cor}});
const r=await fetch(api+'/estado',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({final:{itens:[...e.final.itens,...kits],removidos:[...new Set([...(e.final.removidos||[]),v1])]}})});
if(!r.ok)throw new Error(r.status+' '+await r.text());
await new Promise(s=>setTimeout(s,3000));
const d=(await get()).estado;
console.log('final',e.final.itens.length,'->',d.final.itens.length);
console.log(d.final.itens.filter(i=>i.tipo==='kit').map(i=>i.cor+': '+i.rel).join('\n'));
console.log('removidos',d.final.removidos,'escolhas',JSON.stringify(d.escolhas),'etapas',JSON.stringify(d.etapas));
