// base X dourada na poltrona PU (91467). SO RODAR COM AUTORIZACAO (65 creditos por vista). uso: node gerar.mjs frente45|costas45
import fs from 'fs';
const t=process.argv[2];if(!['frente45','costas45'].includes(t))throw new Error('vista?');
const env=fs.readFileSync('C:/Users/USER/Desktop/Projeto/Kit-Ferramenta-Marketing-Drossi/gerador-imagens-ia/.env','utf8');
const KEY=(env.match(/^MAGNIFIC_API_KEY\s*=\s*(.+)$/m)||[])[1]?.trim().replace(/^["']|["']$/g,'');if(!KEY)throw new Error('sem chave');
const aqui=decodeURIComponent(new URL('.',import.meta.url).pathname.slice(1));
const base='W:/2026/Dmov/Correções de Fotos/Marisa';const dir=r=>base+'/'+fs.readdirSync(base).find(x=>x.startsWith(r+' '));
const u=f=>'data:image/'+(f.endsWith('png')?'png':'jpeg')+';base64,'+fs.readFileSync(f).toString('base64');
const img=[u(aqui+`previas/guia_${t}.png`),u(dir('91467')+'/Bege/'+(t==='frente45'?'foto_02.jpg':'foto_07.jpg'))];
const prompt=fs.readFileSync(aqui+'prompt_base.txt','utf8').trim();
const reg=aqui+`run_${t}.json`;
fs.writeFileSync(reg,'{"id":null,"aviso":"pedido enviado, sem resposta ainda"}',{flag:'wx'});   // trava antes de enviar
const API='https://api.magnific.com/v1/ai/flows';
const r=await fetch(API+'/8fwxIrUjeZ/run',{method:'POST',headers:{'x-magnific-api-key':KEY,'Content-Type':'application/json'},body:JSON.stringify({inputs:{imagem_4:img,prompt_3:prompt}})});
const j=await r.json().catch(()=>({}));
const id=j.workflow_run_identifier||j.id||j.run_id||j.data?.workflow_run_identifier||j.data?.id||j.data?.run_id;
fs.writeFileSync(reg,JSON.stringify({http:r.status,id:id||null,resposta:j}));
if(!r.ok||!id){console.log('ERRO',r.status,JSON.stringify(j).slice(0,400));process.exit(2)}
console.log('run',id);
fs.mkdirSync(aqui+'ia',{recursive:true});
for(let k=0;k<110;k++){await new Promise(s=>setTimeout(s,5000));
 let d;try{const s=await (await fetch(`${API}/runs/${id}`,{headers:{'x-magnific-api-key':KEY}})).json();d=s.data||s}catch{continue}
 const st=String(d.status||'').toLowerCase();const urls=[];const add=x=>{x=(x&&x.url)||x;if(typeof x==='string'&&x&&!urls.includes(x))urls.push(x)};
 if(Array.isArray(d.result?.images))d.result.images.forEach(add);if(typeof d.output==='string')add(d.output);if(Array.isArray(d.output))d.output.forEach(add);if(Array.isArray(d.outputs))d.outputs.forEach(add);
 if(d.result&&typeof d.result==='object')(JSON.stringify(d.result).match(/https?:[^"\s]+/g)||[]).forEach(add);
 if(['completed','succeeded','success','completed_with_errors'].includes(st)&&urls.length){
  const b=Buffer.from(await (await fetch(urls[0])).arrayBuffer());const nome=`Bege_${t}_base-x_2k_${String(id).slice(0,6)}_v1.png`;
  fs.writeFileSync(aqui+'ia/'+nome,b,{flag:'wx'});console.log('SALVO',nome,b.length,'custo',d.cost??d.credits??'?');break}
 if(['failed','error','cancelled','canceled'].includes(st)){console.log('FALHOU',st,JSON.stringify(d).slice(0,300));break}
}
