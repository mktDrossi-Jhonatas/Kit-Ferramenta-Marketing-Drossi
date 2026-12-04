// ambiente 96094 Whisky: sala aprovada da 96222, troca so o tecido. SO RODAR COM AUTORIZACAO (65).
import fs from 'fs';
const cor=process.argv[2];if(!['Bege'].includes(cor))throw new Error('cor?');
const env=fs.readFileSync('C:/Users/USER/Desktop/Projeto/Kit-Ferramenta-Marketing-Drossi/gerador-imagens-ia/.env','utf8');
const KEY=(env.match(/^MAGNIFIC_API_KEY\s*=\s*(.+)$/m)||[])[1]?.trim().replace(/^["']|["']$/g,'');
const base='W:/2026/Dmov/Correções de Fotos/Marisa';
const dir=(r)=>base+'/'+fs.readdirSync(base).find(x=>x.startsWith(r+' '));
const aqui=decodeURIComponent(new URL('.',import.meta.url).pathname.slice(1));process.chdir(aqui);
const nov=dir('96094')+'/_novas',reg=`run_${cor}.json`;
if(fs.existsSync(reg))throw new Error('ja existe um pedido: '+fs.readFileSync(reg));
const img=[nov+'/'+fs.readdirSync(nov).find(x=>x.startsWith('Whisky_ambiente_2k_sala_')),nov+'/'+'Bege_frente45_pe-ferro_v1.jpg'].map(f=>'data:image/'+(f.endsWith('png')?'png':'jpeg')+';base64,'+fs.readFileSync(f).toString('base64'));
const alvo={Whisky:'the warm caramel-brown whisky synthetic leather of the second reference, in exactly that colour, a rich whisky tan with a golden amber undertone',Bege:'the light cream ivory synthetic leather of the second reference, in exactly that colour, a soft creamy off-white with a faint warm yellow undertone, light and luminous, neither grey, nor pink, nor orange'}[cor];
const prompt=`Edit the first reference photo, an interior photograph with a whisky brown leather armchair. The second reference photo is a studio photograph of the same armchair upholstered in the target material and colour.

CHANGE ONLY THE UPHOLSTERY OF THE ARMCHAIR: replace the whisky brown leather with ${alvo}. The material is smooth synthetic leather (polyurethane) with the same fine pebbled leather grain of the second reference, small closely spaced pores, the same size on every surface and following each curve. Satin-gloss finish with real polish: where the daylight grazes the top of the backrest, the armrests, the seat and the front edge of the seat the surface shows soft, wide, smooth highlights that follow the shape and fall off gradually into the shadows. The colour is perfectly even across every panel, with no stains, blotches or mottling, and no round mark on the side panel; only the natural light and shadow of the room vary the tone. It is clearly a warm beige cream, distinct from white. The upholstery is plain: flat panels with only the seams of the first reference, with no buttons and no tufting. Render it as real physical furniture photographed in this room with a professional full-frame camera, crisp and sharp.

LIGHT AND SHADOW: keep exactly the same lighting as in the first reference, with the same clear volume: the sunlit seat is bright, while the inner corner of the backrest, the shadow cast by the arm, the front face of the seat and the outer arm panel have the same well-defined soft shadows, so the armchair is firmly integrated into the room.

KEEP EVERYTHING ELSE IDENTICAL, in exactly the same position, size and framing, aligned pixel for pixel with the first reference: the shape, outline, proportions and seams of the armchair, its four thin black steel legs, including the two flat posts that run up the outside of the side panel, exactly as drawn in the first reference, the fluted wood panel, the floor lamp, the framed artwork, the wall moulding, the wooden sideboard and the objects on it, the round side table with its vase and dried branches, the curtains, the olive tree and planter, the rug, the herringbone floor, the exposure and the camera angle.

One single full-frame square photograph, photorealistic, ultra-detailed, tack sharp on the armchair, with no lettering anywhere.`;
fs.writeFileSync(`prompt_${cor}.txt`,prompt);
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
  const b=Buffer.from(await (await fetch(urls[0])).arrayBuffer());let n=1,nome;do{nome=`${cor}_ambiente_2k_sala_${String(id).slice(0,6)}_v${n++}.png`}while(fs.existsSync(nov+'/'+nome));
  fs.writeFileSync(nov+'/'+nome,b,{flag:'wx'});fs.writeFileSync(`saida_${cor}.txt`,nov+'/'+nome);console.log('SALVO',nome,b.length,'custo',d.cost??d.credits??'?');break}
 if(['failed','error','cancelled','canceled'].includes(st)){console.log('FALHOU',st,JSON.stringify(d).slice(0,300));break}
}
