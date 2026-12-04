import fs from 'fs';import crypto from 'crypto';
const get=async(id)=>await(await fetch('http://localhost:3700/api/produto/'+id)).json();
const h=(f)=>crypto.createHash('md5').update(fs.readFileSync(f)).digest('hex');
const novas=new Map();
for(const id of ['elisa-2','elisa-20']){const j=await get(id),d=j.dados.pasta.split(String.fromCharCode(92)).join('/')+'/';for(const i of j.estado.final.itens)if(i.tipo==='costas45'&&/abaixada/.test(i.rel))novas.set(h(d+i.rel),id)}
console.log('origens novas',novas.size);
for(const id of ['elisa-2','elisa-20','elisa-25','elisa-10','elisa-34','elisa-37','elisa-70']){const j=await get(id),d=j.dados.pasta.split(String.fromCharCode(92)).join('/')+'/';
 const c=j.estado.final.itens.filter(i=>i.tipo==='costas45'&&!/sofa/.test(i.rel));
 const ruins=c.filter(i=>!novas.has(h(d+i.rel)));console.log(id,'costas',c.length,'com a base corrigida',c.length-ruins.length,ruins.map(i=>i.rel).join(' '),'|',c.slice(0,2).map(i=>i.rel).join(' '))}
