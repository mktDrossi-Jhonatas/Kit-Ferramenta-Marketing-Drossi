# kit de 2 da 90889 a partir das frentes. Local, sem credito.
import sys,glob
APP='C:/Users/USER/Desktop/Projeto/Kit-Ferramenta-Marketing-Drossi/correcao-fotos-antigas'
sys.path.insert(0,APP)
from PIL import Image,ImageDraw,ImageFont
import kit_foto as k
D='previas/'
cores=['Bege','Whisky','Camel','Nozes','Branco','Preto','Verde']
import numpy as np
from PIL import ImageFilter
# protege a peca inteira (o Branco sumia no fundo branco): silhueta tirada da foto em Preto, mesma geometria
import cv2
_p=np.asarray(Image.open(D+'Preto_frente45.jpg').convert('L').resize((2048,2048),Image.LANCZOS))
_s=cv2.morphologyEx(np.uint8(_p<135)*255,cv2.MORPH_OPEN,np.ones((3,3)))
_s=cv2.morphologyEx(_s,cv2.MORPH_CLOSE,np.ones((21,21)))
# soma as mascaras de couro e ferro do recolor: o brilho claro do braco nao pode virar fundo
_m=np.asarray(Image.open('previas/masc_frente45.png').convert('L').resize((2048,2048)))
_f=np.asarray(Image.open('previas/ferro_frente45.png').convert('L').resize((2048,2048)))
_s=np.maximum(_s,np.maximum(_m,_f))
TEC=cv2.GaussianBlur(_s,(0,0),1).astype(np.float32)/255
Image.fromarray(_s).resize((700,700)).save('previas/silhueta.jpg')
def preparar(caminho,nuc):
    a=np.asarray(Image.open(caminho).convert('RGB').resize((2048,2048),Image.LANCZOS)).astype(np.float32)
    plano=np.asarray(k.g.fundo_plano(k.g.abrir(caminho)).convert('RGB').resize((2048,2048),Image.LANCZOS)).astype(np.float32)
    peca=TEC[...,None]
    H,W=a.shape[:2];nx,ny,nw,nh=nuc
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    s=lambda t:t*t*t*(t*(6*t-15)+10)
    cl=lambda t:s(np.clip(t,0,1))
    al=cl((nx+nw*1.05-xx)/(nw*.45))*cl((min(H*.985,ny+nh*1.16)-yy)/(nh*.28))*cl((xx-W*.02)/(W*.12))*cl((yy-H*.02)/(H*.10))
    # a sombra a direita so esmaece abaixo do assento; o resto do fundo continua o plano
    sombra=255-(255-plano)*al[...,None]
    return Image.fromarray(np.clip(sombra*(1-peca)+a*peca+.5,0,255).astype(np.uint8))
_,caixa,nuc=k.preparar(D+'Preto_frente45.jpg')   # mesma peca: um enquadramento so
for c in cores:
    with open(f'previas/{c}_kit2.jpg','wb') as fh: fh.write(k.g.jpeg_ate(k.g.montar(preparar(D+f'{c}_frente45.jpg',nuc),caixa,2)))
g=Image.new('RGB',(3200,1700),'white');d=ImageDraw.Draw(g);f=ImageFont.truetype('arialbd.ttf',40)
for i,c in enumerate(cores):
    x,y=i%4*800,i//4*850
    g.paste(Image.open(f'previas/{c}_kit2.jpg').convert('RGB').resize((800,800),Image.LANCZOS),(x,y+50));d.text((x+14,y+6),c,fill='black',font=f);d.rectangle((x+1,y+50,x+798,y+848),outline=(215,215,215))
g.save(sys.argv[1],quality=92)
