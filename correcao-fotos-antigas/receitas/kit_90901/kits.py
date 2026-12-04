# conjunto 90901 (2 poltronas em cima, namoradeira embaixo) das frentes aprovadas. Local, sem credito.
import sys
APP='C:/Users/USER/Desktop/Projeto/Kit-Ferramenta-Marketing-Drossi/correcao-fotos-antigas'
sys.path.insert(0,APP)
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
import kit_foto as k
R=APP+'/receitas/'
PECAS={'pol':R+'base-alta_poltrona_90889/previas/','sofa':R+'base-alta_pu_90893/previas/'}
def silhueta(D):   # mesma geometria em todas as cores: protege o estofado claro de virar fundo
    p=np.asarray(Image.open(D+'Preto_frente45.jpg').convert('L').resize((2048,2048),Image.LANCZOS))
    s=cv2.morphologyEx(np.uint8(p<135)*255,cv2.MORPH_OPEN,np.ones((3,3)))
    s=cv2.morphologyEx(s,cv2.MORPH_CLOSE,np.ones((21,21)))
    for f in ('masc_frente45.png','ferro_frente45.png'):
        s=np.maximum(s,np.asarray(Image.open(D+f).convert('L').resize((2048,2048))))
    return s
def preparar(D,c,S,nuc):
    cam=D+f'{c}_frente45.jpg'
    a=np.asarray(Image.open(cam).convert('RGB').resize((2048,2048),Image.LANCZOS)).astype(np.float32)
    plano=np.asarray(k.g.fundo_plano(k.g.abrir(cam)).convert('RGB').resize((2048,2048),Image.LANCZOS)).astype(np.float32)
    peca=(cv2.GaussianBlur(S,(0,0),1).astype(np.float32)/255)[...,None]
    H,W=a.shape[:2];nx,ny,nw,nh=nuc
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    sm=lambda t:t*t*t*(t*(6*t-15)+10); cl=lambda t:sm(np.clip(t,0,1))
    al=cl((nx+nw*1.05-xx)/(nw*.45))*cl((min(H*.985,ny+nh*1.16)-yy)/(nh*.28))*cl((xx-W*.02)/(W*.12))*cl((yy-H*.02)/(H*.10))
    sombra=255-(255-plano)*al[...,None]
    return Image.fromarray(np.clip(sombra*(1-peca)+a*peca+.5,0,255).astype(np.uint8))
S={n:silhueta(D) for n,D in PECAS.items()}
G={}
for n,D in PECAS.items():
    Image.fromarray(S[n]).resize((700,700)).save(R+f'kit_90901/previas/silhueta_{n}.jpg')
    _,caixa,nuc=k.preparar(D+'Preto_frente45.jpg'); G[n]=(caixa,nuc)
dims={'pol':(81,64,64),'sofa':(81,114,64)}
cores=['Bege','Whisky','Camel','Nozes','Branco','Preto','Verde']
for c in cores:
    it={n:(preparar(D,c,S[n],G[n][1]),G[n][0],G[n][1]) for n,D in PECAS.items()}
    im=k.montar_misto([it['pol'],it['pol'],it['sofa']],3,[dims['pol'],dims['pol'],dims['sofa']])
    with open(R+f'kit_90901/previas/{c}_conjunto.jpg','wb') as fh: fh.write(k.g.jpeg_ate(im))
    print(c,im.size)
g=Image.new('RGB',(3200,1700),'white');d=ImageDraw.Draw(g);f=ImageFont.truetype('arialbd.ttf',40)
for i,c in enumerate(cores):
    x,y=i%4*800,i//4*850
    g.paste(Image.open(R+f'kit_90901/previas/{c}_conjunto.jpg').convert('RGB').resize((800,800),Image.LANCZOS),(x,y+50));d.text((x+14,y+6),c,fill='black',font=f);d.rectangle((x+1,y+50,x+798,y+848),outline=(215,215,215))
g.save(sys.argv[1],quality=92)
