// Whisky por IA a partir do Bege aprovado (raiz escura das demais). uso: node whisky.mjs frente45|costas45   (50 creditos)
import fs from 'fs';
const alvo=process.argv[2],F=JSON.parse(fs.readFileSync('fontes.json'));if(!F[alvo])throw new Error('alvo?');
const R=JSON.parse(fs.readFileSync('../../data/prompts_flow_aberto.json','utf8')).Corano;
let t=fs.readFileSync('prompt.txt','utf8');
const velho=' The velvet pile, its brush marks and its mottled shading disappear completely, replaced by the leather surface.';
if(!t.includes(velho)||!t.includes('{COR}'))throw new Error('prompt base inesperado');
t=t.replace(velho,'').split('{COR}').join(R.cores.Whisky).replace('{GRAO}',R.graos.Whisky);
fs.writeFileSync('prompt_whisky.txt',t);
const API='http://localhost:3700/api/produto/marisa-13';const get=async()=>await(await fetch(API)).json();
if((await get()).estado.runs.some(r=>r.status==='rodando'||(r.cor==='Whisky'&&r.alvo===alvo&&r.fluxo==='flow_aberto')))throw new Error('ja rodando/feito');
const r=await fetch(API+'/flow-aberto',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({confirmo:true,foto:F[alvo],prompt:t,alvo,cor:'Whisky',rotulo:'sintetico Whisky'})});
const j=await r.json();console.log(r.status,JSON.stringify(j));if(!r.ok)process.exit(1);
let u;for(let k=0;k<90;k++){await new Promise(s=>setTimeout(s,6000));u=(await get()).estado.runs.find(x=>x.runId===j.runId);if(u&&u.status!=='rodando')break}
console.log(u.status,u.arquivos,u.erro||'');
