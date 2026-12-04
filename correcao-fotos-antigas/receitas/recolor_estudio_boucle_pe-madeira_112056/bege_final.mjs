// Bege aprovado (frente 2K + costas da 102820) -> producao final da 112056; costas copiada sem sobrescrever
import fs from 'fs';
const API='http://localhost:3700/api/produto/';
const get=async(id)=>await(await fetch(API+id)).json();
const post=async(r,b,raw)=>{const x=await fetch(API+'marisa-35'+r,{method:'POST',headers:raw?{}:{'Content-Type':'application/json'},body:raw?b:JSON.stringify(b)});const t=await x.text();if(!x.ok)throw new Error(r+' '+x.status+' '+t);return t};
const dirDe=(j)=>j.dados.pasta.split(String.fromCharCode(92)).join('/')+'/';
const p=await get('marisa-35'),o=await get('elisa-50'),e=p.estado,dir=dirDe(p);
if((e.runs||[]).some(r=>r.status==='rodando'))throw new Error('em andamento');
fs.mkdirSync(dir+'_novas',{recursive:true});
const F={frente45:'_novas/Bege_frente45_2k_m1LpgZ_v1.png',costas45:'_novas/Bege_costas45_elisa102820_v1.png'};
fs.copyFileSync(dirDe(o)+'_novas/Bege_costas45_aberto_runVaGEeZ_1_v1.png',dir+F.costas45,fs.constants.COPYFILE_EXCL);
const novos=Object.entries(F).map(([tipo,rel])=>({rel,tipo,cor:'Bege'}));
await post('/estado',{coresOrigem:{...(e.coresOrigem||{}),'Bege|frente45':F.frente45,'Bege|costas45':F.costas45},escolhas:{'Bege|frente':F.frente45.slice(7),'Bege|costas':F.costas45.slice(7)},final:{itens:[...(e.final?.itens||[]),...novos],removidos:e.final?.removidos||[]}});
fs.writeFileSync('fontes.json',JSON.stringify(F));
// mascara local da frente nova
await post('/mascara/gerar',{foto:F.frente45});
for(let i=0;i<100;i++){await new Promise(z=>setTimeout(z,3000));const m=(await get('marisa-35')).estado.mascaras?.[F.frente45];if(m&&m.status!=='gerando'){console.log(JSON.stringify(m));break}}
const x=await fetch(API+'marisa-35/mascara?foto='+encodeURIComponent(F.frente45));fs.writeFileSync('m_frente45_orig.png',Buffer.from(await x.arrayBuffer()));
const q=await get('marisa-35');console.log('final',q.estado.final.itens.map(i=>i.cor+' '+i.tipo).join(', '));
const c=o.estado.final.itens.filter(i=>/frente45|costas45/.test(i.tipo));console.log(c.map(i=>i.rel).join('\n'));
