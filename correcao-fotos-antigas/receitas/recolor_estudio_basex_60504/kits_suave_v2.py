# Kits de 2 com a logica do app (kit_foto.py), so com a faixa de esmaecer da sombra mais larga e curva mais suave. Nao altera o app.
import sys,os,io,glob
APP='C:/Users/USER/Desktop/Projeto/Kit-Ferramenta-Marketing-Drossi/correcao-fotos-antigas'
sys.path.insert(0,APP)
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
import kit_foto as k
O='C:/Users/USER/AppData/Local/Temp/claude/24e6ce73db33f066/58790aa4-2b5c-4086-ac1d-2a88d482fac1/scratchpad/fix/'
def suave(im,caixa):
    a=np.asarray(im).astype(np.float32);H,W=a.shape[:2]
    nx,ny,nw,nh=caixa
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    # distancia ate fora do corpo: a sombra some aos poucos, sem corte reto, terminando antes da borda da foto
    x0=nx+nw*.55;x1=nx+nw*1.035
    tx=np.clip((x1-xx)/(x1-x0),0,1)
    y0=ny+nh*.86;y1=min(H*.985,ny+nh*1.22)
    ty=np.clip((y1-yy)/(y1-y0),0,1)
    tl=np.clip((xx-W*.02)/(W*.16),0,1);tt=np.clip((yy-H*.02)/(H*.12),0,1)
    s=lambda t:t*t*t*(t*(6*t-15)+10)
    al=s(tx)*s(ty)*s(tl)*s(tt)
    al=np.maximum(al,np.maximum(TEC,OURO(a)))
    out=255.0-(255.0-a)*al[...,None]
    return Image.fromarray(np.clip(out+.5,0,255).astype(np.uint8))
_m=Image.open(APP+'/receitas/recolor_estudio_basex_60504/m_frente45_suave.png').convert('L').resize((2048,2048),Image.BICUBIC)
TEC=np.asarray(_m.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(2))).astype(np.float32)/255   # tecido inteiro protegido
def OURO(a):   # base dourada, com folga curta
    c=(a.max(-1)-a.min(-1))>26
    i=Image.fromarray((c*255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(3))
    return np.asarray(i).astype(np.float32)/255
CAIXA=None
k.suaviza_bordas=suave
cores=['Bege','Azul-Marinho','Cinza','Grafite','Marrom','Marrom-Rato','Preto']
for c in cores:
    f=O+c+('_frente45_v3.png' if c=='Bege' else '_frente45_v3.jpg')
    im,caixa,nuc=k.preparar(f)
    caixa=(280,263,1497,1663)   # mesma caixa nas 7 cores (no Bege o fundo claro encolhia a caixa)
    kit=k.g.montar(im,caixa,2)
    with open(O+c+'_kit2_v2.jpg','wb') as fh: fh.write(k.g.jpeg_ate(kit))
W_='W:/2026/Dmov/Corre*Fotos/Marisa/'
b=glob.glob(W_+'60504 *')[0]+'/_novas/';r=glob.glob(W_+'47375 *')[0]+'/_novas/'
L=[(O+c+'_kit2_v2.jpg',c) for c in cores]+[(glob.glob(b+'Bege_kit2*')[0],'ANTES (Bege)'),(glob.glob(r+'Bege_kit2*')[0],'47375 aprovada')]
im=Image.new('RGB',(3*800,3*560),'white');d=ImageDraw.Draw(im)
for i,(p,t) in enumerate(L):
    a=Image.open(p).convert('RGB').resize((1600,1600),Image.LANCZOS).crop((60,430,1540,1230));a=a.resize((790,427),Image.LANCZOS)
    im.paste(a,(i%3*800,i//3*560+22));d.text((i%3*800+6,i//3*560+5),t,fill='black')
im.save(O+'60504_kits_v2.jpg',quality=93)
z=Image.new('RGB',(2400,1100),'white');d=ImageDraw.Draw(z)
for i,(p,t) in enumerate([L[7],L[0],L[8]]):
    a=Image.open(p).convert('RGB').resize((2048,2048),Image.LANCZOS).crop((330,620,1130,1620));z.paste(a.resize((790,987),Image.LANCZOS),(i*800,20));d.text((i*800+4,4),t if i else 'ANTES (Bege)',fill='black')
z.save(O+'kits_zoom.png')

T=Image.new('RGB',(2100,600),'white')
for i,c in enumerate(('Bege','Cinza','Marrom-Rato')):
    T.paste(Image.open(O+c+'_kit2_v2.jpg').convert('RGB').crop((600,600,1100,1400)).resize((690*500//500,600)),(i*700,0))
# o tecido nao pode mudar em relacao a foto preparada sem o esmaecer
for c in cores:
    f=O+c+('_frente45_v3.png' if c=='Bege' else '_frente45_v3.jpg');o=k.g.fundo_plano(k.g.abrir(f));q=suave(o,(286,269,1485,1628))
    d=np.abs(np.asarray(o).astype(int)-np.asarray(q)).max(-1);m=np.asarray(_m)>250;print(c,'tecido: diferenca max',int(d[m].max()))
