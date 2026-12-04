// mascaras para as fotos Whisky: parte das mascaras suaves do Bege (mesmo enquadramento) e o contorno.py encosta na borda real
import fs from 'fs';
const F={frente45:'_novas/Whisky_frente45_aberto_runWmfndx_1_v1.png',costas45:'_novas/Whisky_costas45_aberto_runkP65yg_1_v1.png'};
fs.writeFileSync('fontes.json',JSON.stringify(F));
for(const t in F)fs.copyFileSync(`../m_${t}_suave.png`,`m_${t}_seg.png`);
