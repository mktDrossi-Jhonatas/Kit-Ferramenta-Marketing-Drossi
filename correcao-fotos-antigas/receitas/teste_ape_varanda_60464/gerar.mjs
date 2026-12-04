// TESTE ape com varanda (60464 Bege). UMA geracao autorizada (65 creditos). uso: node gerar.mjs
import fs from 'fs';
const env=fs.readFileSync('C:/Users/USER/Desktop/Projeto/Kit-Ferramenta-Marketing-Drossi/gerador-imagens-ia/.env','utf8');
const KEY=(env.match(/^MAGNIFIC_API_KEY\s*=\s*(.+)$/m)||[])[1]?.trim().replace(/^["']|["']$/g,'');if(!KEY)throw new Error('sem chave');
const aqui=new URL('.',import.meta.url);
const base='W:/2026/Dmov/Correções de Fotos/Marisa';const dir=r=>base+'/'+fs.readdirSync(base).find(x=>x.startsWith(r+' '));
const u=(f)=>'data:image/'+(f.endsWith('png')?'png':'jpeg')+';base64,'+fs.readFileSync(f).toString('base64');
const n=dir('60464')+'/';const img=[u(n+'_novas/Bege_frente45_base-corrigida_v3.png'),u(n+'_novas/Grafite_frente45_base-corrigida_v3.jpg'),u(new URL('site_foto01_espelhada.jpg',aqui).pathname.slice(1).replace(/%20/g,' '))];
const prompt=fs.readFileSync(new URL('prompt_sala.txt',aqui),'utf8').trim();
const reg=new URL('run_base.json',aqui);
fs.writeFileSync(reg,'{"id":null,"aviso":"pedido enviado, sem resposta ainda"}',{flag:'wx'});   // trava antes de enviar
const API='https://api.magnific.com/v1/ai/flows';
const r=await fetch(API+'/8fwxIrUjeZ/run',{method:'POST',headers:{'x-magnific-api-key':KEY,'Content-Type':'application/json'},body:JSON.stringify({inputs:{imagem_4:img,prompt_3:prompt}})});
const j=await r.json().catch(()=>({}));
const id=j.workflow_run_identifier||j.id||j.run_id||j.data?.workflow_run_identifier||j.data?.id||j.data?.run_id;
fs.writeFileSync(reg,JSON.stringify({http:r.status,id:id||null,resposta:j}));
if(!r.ok||!id){console.log('ERRO',r.status,JSON.stringify(j).slice(0,400));process.exit(2)}
console.log('run',id);
const nov=dir('60464')+'/_novas';
for(let k=0;k<110;k++){await new Promise(s=>setTimeout(s,5000));
 let d;try{const s=await (await fetch(`${API}/runs/${id}`,{headers:{'x-magnific-api-key':KEY}})).json();d=s.data||s}catch{continue}
 const st=String(d.status||'').toLowerCase();const urls=[];const add=x=>{x=(x&&x.url)||x;if(typeof x==='string'&&x&&!urls.includes(x))urls.push(x)};
 if(Array.isArray(d.result?.images))d.result.images.forEach(add);if(typeof d.output==='string')add(d.output);if(Array.isArray(d.output))d.output.forEach(add);if(Array.isArray(d.outputs))d.outputs.forEach(add);
 if(d.result&&typeof d.result==='object')(JSON.stringify(d.result).match(/https?:[^"\s]+/g)||[]).forEach(add);
 if(['completed','succeeded','success','completed_with_errors'].includes(st)&&urls.length){
  const b=Buffer.from(await (await fetch(urls[0])).arrayBuffer());const nome=`TESTE_Bege_ape-varanda_2k_${String(id).slice(0,6)}_v1.png`;
  fs.writeFileSync(nov+'/'+nome,b,{flag:'wx'});fs.writeFileSync(new URL('saida_base.txt',aqui),nov+'/'+nome);console.log('SALVO',nome,b.length,'custo',d.cost??d.credits??'?');break}
 if(['failed','error','cancelled','canceled'].includes(st)){console.log('FALHOU',st,JSON.stringify(d).slice(0,300));break}
}
