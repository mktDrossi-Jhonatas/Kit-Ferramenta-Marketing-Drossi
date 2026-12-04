# kit de 2 da 60533: mesma logica das receitas da 60504 (kit_foto.py + esmaecer suave), base preta. Local, sem credito.
import sys,glob
APP='C:/Users/USER/Desktop/Projeto/Kit-Ferramenta-Marketing-Drossi/correcao-fotos-antigas'
sys.path.insert(0,APP)
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
import kit_foto as k
D=glob.glob('W:/2026/Dmov/Corre*/Marisa/60477 *')[0]+'/_novas/'
_m=Image.open(APP+'/receitas/recolor_estudio_basex_60504/m_frente45_suave.png').convert('L').resize((2048,2048),Image.BICUBIC)
TEC=np.asarray(_m.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(2))).astype(np.float32)/255
def BASE(a):   # base preta, com folga curta
    c=a.max(-1)<110
    i=Image.fromarray((c*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(3))
    return np.asarray(i).astype(np.float32)/255
def suave(im,caixa):
    a=np.asarray(im).astype(np.float32);H,W=a.shape[:2];nx,ny,nw,nh=caixa
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    x0=nx+nw*.55;x1=nx+nw*1.035;tx=np.clip((x1-xx)/(x1-x0),0,1)
    y0=ny+nh*.86;y1=min(H*.985,ny+nh*1.22);ty=np.clip((y1-yy)/(y1-y0),0,1)
    tl=np.clip((xx-W*.02)/(W*.16),0,1);tt=np.clip((yy-H*.02)/(H*.12),0,1)
    s=lambda t:t*t*t*(t*(6*t-15)+10)
    al=s(tx)*s(ty)*s(tl)*s(tt)
    al=np.maximum(al,np.maximum(TEC,BASE(a)))
    return Image.fromarray(np.clip(255-(255-a)*al[...,None]+.5,0,255).astype(np.uint8))
k.suaviza_bordas=suave
cores=['Bege','Azul-Marinho','Cinza','Grafite','Marrom','Marrom-Rato','Preto']
for c in cores:
    im,caixa,nuc=k.preparar(D+f'{c}_frente45_base-preta_v1.jpg')
    caixa=(280,263,1497,1663)
    with open(f'previas/{c}_kit2_base-preta_v1.jpg','wb') as fh: fh.write(k.g.jpeg_ate(k.g.montar(im,caixa,2)))
g=Image.new('RGB',(3200,1000),'white');d=ImageDraw.Draw(g)
for i,c in enumerate(cores):
    g.paste(Image.open(f'previas/{c}_kit2_base-preta_v1.jpg').convert('RGB').resize((800,800),Image.LANCZOS),(i%4*800,i//4*500-150 if False else i//4*500))
g=Image.new('RGB',(3200,1640),'white');d=ImageDraw.Draw(g)
for i,c in enumerate(cores):
    g.paste(Image.open(f'previas/{c}_kit2_base-preta_v1.jpg').convert('RGB').resize((800,800),Image.LANCZOS),(i%4*800,i//4*820+20));d.text((i%4*800+8,i//4*820+6),c,fill='black')
g.save('previas/grade.jpg',quality=92)
