// troca de tecido Suede (37010) -> Sintetico PU na poltrona Marisa 92020. uso: node rodar.mjs frente45|costas45   (50 creditos por foto)
import fs from 'fs';
const alvo=process.argv[2];if(!['frente45','costas45'].includes(alvo))throw new Error('alvo?');
const R=JSON.parse(fs.readFileSync('../../data/prompts_flow_aberto.json','utf8')).Corano;
let t=R.texto;
const troca=(a,b)=>{if(!t.includes(a))throw new Error('trecho nao achado: '+a);t=t.replace(a,b)};
troca('where the light hits the curved edges (the top of the backrest, the armrests, the seat edge, the tufting buttons and the ridges between the tufts)','where the light hits the curved edges (the top of the backrest, the armrests and the front edge of the seat)');
troca('such as at the tufted points and where the arm meets the seat.','such as where the arm meets the seat. The upholstery is plain and smooth: flat panels with only the seams that are in the photo, with no buttons and no tufting. The velvet pile, its brush marks and its mottled shading disappear completely, replaced by the leather surface.');
troca('every seam, tufting line, piping and fold','every seam, piping and fold');
fs.writeFileSync('prompt.txt',t);
const API='http://localhost:3700/api/produto/marisa-14';
const r=await fetch(API+'/tecido-outro',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({confirmo:true,origem:'marisa-4',tecido:'Corano',texto:t,itens:[{cor:'Bege',tipo:alvo}]})});
const j=await r.json();console.log(r.status,JSON.stringify(j));if(!r.ok)process.exit(1);
let u;for(let k=0;k<90;k++){await new Promise(s=>setTimeout(s,6000));const q=await(await fetch(API)).json();u=q.estado.runs.filter(x=>x.alvo===alvo&&x.cor==='Bege').at(-1);if(u&&u.status!=='rodando')break}
console.log(JSON.stringify({...u,prompt:undefined,textoBase:undefined}),'\n'+(await(await fetch(API)).json()).dados.pasta);
