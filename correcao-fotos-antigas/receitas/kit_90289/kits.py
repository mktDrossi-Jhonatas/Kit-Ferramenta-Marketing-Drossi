# kit de 2 da 90289 a partir das frentes aprovadas da 90282. Local, sem credito.
import sys,glob
APP='C:/Users/USER/Desktop/Projeto/Kit-Ferramenta-Marketing-Drossi/correcao-fotos-antigas'
sys.path.insert(0,APP)
from PIL import Image,ImageDraw,ImageFont
import kit_foto as k
D=glob.glob('W:/2026/Dmov/Corre*/Marisa/90282 *')[0]+'/_novas/'
cores=['Bege','Whisky','Camel','Nozes','Branco','Preto','Verde']
import numpy as np
from PIL import ImageFilter
# protege o estofado (o Branco sumia no fundo branco) e a madeira; so a sombra esmaece, suave, a direita e embaixo
_m=Image.open(APP+'/receitas/base-x_pu_91467/previas/m92020_frente45.png').convert('L').resize((2048,2048),Image.BICUBIC)
TEC=np.asarray(_m.filter(ImageFilter.GaussianBlur(1))).astype(np.float32)/255
def preparar(caminho,nuc):
    a=np.asarray(Image.open(caminho).convert('RGB').resize((2048,2048),Image.LANCZOS)).astype(np.float32)
    plano=np.asarray(k.g.fundo_plano(k.g.abrir(caminho)).convert('RGB').resize((2048,2048),Image.LANCZOS)).astype(np.float32)
    mad=((a.max(-1)-a.min(-1))>45)
    mad=np.asarray(Image.fromarray((mad*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1))).astype(np.float32)/255
    peca=np.maximum(TEC,mad)[...,None]
    H,W=a.shape[:2];nx,ny,nw,nh=nuc
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    s=lambda t:t*t*t*(t*(6*t-15)+10)
    cl=lambda t:s(np.clip(t,0,1))
    al=cl((nx+nw*1.05-xx)/(nw*.45))*cl((min(H*.985,ny+nh*1.16)-yy)/(nh*.28))*cl((xx-W*.02)/(W*.12))*cl((yy-H*.02)/(H*.10))
    # a sombra a direita so esmaece abaixo do assento; o resto do fundo continua o plano
    sombra=255-(255-plano)*al[...,None]
    return Image.fromarray(np.clip(sombra*(1-peca)+a*peca+.5,0,255).astype(np.uint8))
_,caixa,nuc=k.preparar(D+'Preto_frente45_base-madeira_v1.jpg')   # mesma peca: um enquadramento so
for c in cores:
    with open(f'previas/{c}_kit2_base-madeira_v1.jpg','wb') as fh: fh.write(k.g.jpeg_ate(k.g.montar(preparar(D+f'{c}_frente45_base-madeira_v1.jpg',nuc),caixa,2)))
g=Image.new('RGB',(3200,1700),'white');d=ImageDraw.Draw(g);f=ImageFont.truetype('arialbd.ttf',40)
for i,c in enumerate(cores):
    x,y=i%4*800,i//4*850
    g.paste(Image.open(f'previas/{c}_kit2_base-madeira_v1.jpg').convert('RGB').resize((800,800),Image.LANCZOS),(x,y+50));d.text((x+14,y+6),c,fill='black',font=f);d.rectangle((x+1,y+50,x+798,y+848),outline=(215,215,215))
g.save(sys.argv[1],quality=92)
