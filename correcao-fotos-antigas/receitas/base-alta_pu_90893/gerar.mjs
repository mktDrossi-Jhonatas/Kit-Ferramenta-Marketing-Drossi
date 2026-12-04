// 90893 frente 45 Bege, base industrial ALTA. SO RODAR COM AUTORIZACAO (65).
import fs from 'fs';
const env=fs.readFileSync('C:/Users/USER/Desktop/Projeto/Kit-Ferramenta-Marketing-Drossi/gerador-imagens-ia/.env','utf8');
const KEY=(env.match(/^MAGNIFIC_API_KEY\s*=\s*(.+)$/m)||[])[1]?.trim().replace(/^["']|["']$/g,'');
const base='W:/2026/Dmov/Correções de Fotos/Marisa';
const dir=(r)=>base+'/'+fs.readdirSync(base).find(x=>x.startsWith(r+' '));
process.chdir(decodeURIComponent(new URL('.',import.meta.url).pathname.slice(1)));
const reg='run_frente.json';
if(fs.existsSync(reg))throw new Error('ja existe um pedido: '+fs.readFileSync(reg));
const nov=dir('90893')+'/_novas';fs.mkdirSync(nov,{recursive:true});
const img=[dir('90893')+'/Bege/foto_02.jpg',dir('92034')+'/_novas/Bege_frente45_aberto_runJn0SNi_1_v1.png'].map(f=>'data:image/'+(f.endsWith('png')?'png':'jpeg')+';base64,'+fs.readFileSync(f).toString('base64'));
const prompt=`Create a new high-end studio product photograph of the two-seat sofa shown in the first reference.

GEOMETRY, from the first reference, keep it exactly: the same three-quarter front camera angle, the same proportions, a straight backrest block with rounded top corners, two straight narrow vertical side arms (not flared), one single seat cushion, and the tall matte black square-tube steel base: on each side a rectangular frame that stands on the floor and rises up the OUTSIDE face of the arm panel, with its top bar running along the outer side at about the middle of the arm height, joined by a thin front rail and rear rail under the seat.

MATERIAL AND PHOTOGRAPHY, from the second reference: the same light cream ivory synthetic leather with the same fine natural grain, soft satin sheen and neat stitched seams, the same soft studio lighting, realistic volume, natural creases, and the same seamless white background with a soft contact shadow. The first reference is a flat computer render: make the result look like a real photograph. Smooth upholstery, no tufting, no buttons, no extra cushions.

One single square photograph, the whole sofa centred with even white margins, tack sharp, no text, no logos.`;
fs.writeFileSync('prompt_frente.txt',prompt);
fs.writeFileSync(reg,'{"id":null,"aviso":"pedido enviado, sem resposta ainda"}',{flag:'wx'});
const API='https://api.magnific.com/v1/ai/flows';
const r=await fetch(API+'/8fwxIrUjeZ/run',{method:'POST',headers:{'x-magnific-api-key':KEY,'Content-Type':'application/json'},body:JSON.stringify({inputs:{imagem_4:img,prompt_3:prompt}})});
const j=await r.json().catch(()=>({}));if(!r.ok){console.log('ERRO',r.status,JSON.stringify(j).slice(0,400));process.exit(2)}
const id=j.workflow_run_identifier||j.id||j.run_id||j.data?.workflow_run_identifier||j.data?.id||j.data?.run_id;
fs.writeFileSync(reg,JSON.stringify({id,resposta:j}));console.log('run',id);if(!id)process.exit(3);
for(let k=0;k<110;k++){await new Promise(s=>setTimeout(s,5000));
 const s=await (await fetch(`${API}/runs/${id}`,{headers:{'x-magnific-api-key':KEY}})).json();const d=s.data||s;const st=String(d.status||'').toLowerCase();
 const urls=[];const add=u=>{const x=(u&&u.url)||u;if(typeof x==='string'&&x&&!urls.includes(x))urls.push(x)};
 if(Array.isArray(d.result?.images))d.result.images.forEach(add);if(typeof d.output==='string')add(d.output);if(Array.isArray(d.output))d.output.forEach(add);if(Array.isArray(d.outputs))d.outputs.forEach(add);
 if(d.result&&typeof d.result==='object')(JSON.stringify(d.result).match(/https?:[^"\s]+/g)||[]).forEach(add);
 if(['completed','succeeded','success','completed_with_errors'].includes(st)&&urls.length){
  const b=Buffer.from(await (await fetch(urls[0])).arrayBuffer());let n=1,nome;do{nome=`Bege_frente45_pe-ferro-alta_run${String(id).slice(0,6)}_v${n++}.png`}while(fs.existsSync(nov+'/'+nome));
  fs.writeFileSync(nov+'/'+nome,b,{flag:'wx'});fs.writeFileSync(`saida_frente.txt`,nov+'/'+nome);console.log('SALVO',nome,b.length,'custo',d.cost??d.credits??'?');break}
 if(['failed','error','cancelled','canceled'].includes(st)){console.log('FALHOU',st,JSON.stringify(d).slice(0,300));break}
}
