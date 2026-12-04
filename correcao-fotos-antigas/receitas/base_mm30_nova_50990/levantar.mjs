// lista as fotos finais dos anuncios MM30 (so leitura)
import fs from 'fs';
const out={};
for(const id of ['elisa-20','elisa-25','elisa-32','elisa-10','elisa-34','elisa-37','elisa-38']){
 const j=await(await fetch('http://localhost:3700/api/produto/'+id)).json();
 const it=j.estado.final?.itens||[];
 out[id]={pasta:j.dados.pasta,nome:j.produto?.nome||j.produto?.titulo,itens:it,etapa:j.estado.etapas?.final,rodando:j.estado.runs.some(r=>r.status==='rodando')};
 const c={};for(const i of it)c[i.tipo]=(c[i.tipo]||0)+1;
 console.log(id,j.dados.pasta.split(String.fromCharCode(92)).pop().slice(0,70),'|',it.length,JSON.stringify(c),'| final',out[id].etapa,'| cores',[...new Set(it.map(i=>i.cor))].join(','));
}
fs.writeFileSync('outros_mm30.json',JSON.stringify(out,null,1));
