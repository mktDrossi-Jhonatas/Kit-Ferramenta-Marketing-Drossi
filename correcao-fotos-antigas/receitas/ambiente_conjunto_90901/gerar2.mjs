// ambiente kit 90901 (Whisky). SO RODAR COM AUTORIZACAO (65).
import fs from 'fs';
const t='ambiente';
const env=fs.readFileSync('C:/Users/USER/Desktop/Projeto/Kit-Ferramenta-Marketing-Drossi/gerador-imagens-ia/.env','utf8');
const KEY=(env.match(/^MAGNIFIC_API_KEY\s*=\s*(.+)$/m)||[])[1]?.trim().replace(/^["']|["']$/g,'');if(!KEY)throw new Error('sem chave');
const aqui=decodeURIComponent(new URL('.',import.meta.url).pathname.slice(1));
const base='W:/2026/Dmov/Correções de Fotos/Marisa';const dir=r=>base+'/'+fs.readdirSync(base).find(x=>x.startsWith(r+' '));
const u=f=>'data:image/'+(f.endsWith('png')?'png':'jpeg')+';base64,'+fs.readFileSync(f).toString('base64');
const img=[u(dir('50376')+'/_novas/Grafite_ambiente_sala_v1.jpg'),u(dir('90901')+'/_final/reuso90893_sofa_frente45_Whisky_v1.jpg'),u(dir('90901')+'/_final/reuso90889_poltrona_frente45_Whisky_v1.jpg')];
const prompt=fs.readFileSync(aqui+'prompt2.txt','utf8').trim();
const reg=aqui+'run_whisky2.json';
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
  const b=Buffer.from(await (await fetch(urls[0])).arrayBuffer());const nome=`Whisky_${t}_conjunto_2k_${String(id).slice(0,6)}_v1.png`;
  fs.writeFileSync(aqui+'ia/'+nome,b,{flag:'wx'});console.log('SALVO',nome,b.length,'custo',d.cost??d.credits??'?');break}
 if(['failed','error','cancelled','canceled'].includes(st)){console.log('FALHOU',st,JSON.stringify(d).slice(0,300));break}
}
