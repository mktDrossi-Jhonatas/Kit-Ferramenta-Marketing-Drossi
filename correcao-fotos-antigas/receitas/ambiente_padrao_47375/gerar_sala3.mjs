import fs from 'fs';
const env=fs.readFileSync('C:/Users/USER/Desktop/Projeto/Kit-Ferramenta-Marketing-Drossi/gerador-imagens-ia/.env','utf8');
const KEY=(env.match(/^MAGNIFIC_API_KEY\s*=\s*(.+)$/m)||[])[1]?.trim().replace(/^["']|["']$/g,'');
const base='W:/2026/Dmov/Correções de Fotos/Marisa';
const nov=base+'/'+fs.readdirSync(base).find(x=>x.startsWith('47375 '))+'/_novas';
if(fs.existsSync('run2k_sala3.json'))throw new Error('ja existe um pedido: '+fs.readFileSync('run2k_sala3.json'));
const d=nov.slice(0,-6);const r37=base+'/'+fs.readdirSync(base).find(x=>x.startsWith('37010 '))+'/Bege/';const img=[d+'_novas/Bege_kit2_reuso37010_poltrona_frente45_Bege_v1_ktmwwj_v1.jpg',r37+'foto_01.jpg',r37+'foto_04.jpg'].map(f=>'data:image/'+(f.endsWith('png')?'png':'jpeg')+';base64,'+fs.readFileSync(f).toString('base64'));
const prompt=fs.readFileSync('prompt_sala3.txt','utf8').trim();
const r=await fetch('https://api.magnific.com/v1/ai/flows/8fwxIrUjeZ/run',{method:'POST',headers:{'x-magnific-api-key':KEY,'Content-Type':'application/json'},body:JSON.stringify({inputs:{imagem_4:img,prompt_3:prompt}})});
const j=await r.json().catch(()=>({}));if(!r.ok){console.log('ERRO',r.status,JSON.stringify(j).slice(0,400));process.exit(2)}
const id=j.workflow_run_identifier||j.id||j.run_id||j.data?.workflow_run_identifier||j.data?.id||j.data?.run_id;
fs.writeFileSync('run2k_sala3.json',JSON.stringify({id,resposta:j}),{flag:'wx'});console.log('run',id);if(!id)process.exit(3);
for(let k=0;k<110;k++){await new Promise(s=>setTimeout(s,5000));
 const s=await (await fetch(`https://api.magnific.com/v1/ai/flows/runs/${id}`,{headers:{'x-magnific-api-key':KEY}})).json();const d=s.data||s;const st=String(d.status||'').toLowerCase();
 const urls=[];const add=u=>{const x=(u&&u.url)||u;if(typeof x==='string'&&x&&!urls.includes(x))urls.push(x)};
 if(Array.isArray(d.result?.images))d.result.images.forEach(add);if(typeof d.output==='string')add(d.output);if(Array.isArray(d.output))d.output.forEach(add);if(Array.isArray(d.outputs))d.outputs.forEach(add);
 if(d.result&&typeof d.result==='object')(JSON.stringify(d.result).match(/https?:[^"\\s]+/g)||[]).forEach(add);
 if(['completed','succeeded','success','completed_with_errors'].includes(st)&&urls.length){
  const b=Buffer.from(await (await fetch(urls[0])).arrayBuffer());let n=1,nome;do{nome=`Bege_ambiente_2k_sala3_${String(id).slice(0,6)}_v${n++}.png`}while(fs.existsSync(nov+'/'+nome));
  fs.writeFileSync(nov+'/'+nome,b,{flag:'wx'});console.log('SALVO',nome,b.length,'custo',d.cost??d.credits??'?');break}
 if(['failed','error','cancelled','canceled'].includes(st)){console.log('FALHOU',st,JSON.stringify(d).slice(0,300));break}
}
