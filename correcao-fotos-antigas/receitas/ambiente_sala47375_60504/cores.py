# ambientes 60504: sala com base X (IA) + estofado das 7 cores JA APROVADAS na 47375, pela mascara dela. Gratis.
import glob,os,numpy as np,cv2
from PIL import Image,ImageDraw
A=os.path.dirname(os.path.abspath(__file__))+'/'
S='C:/Users/USER/AppData/Local/Temp/claude/24e6ce73db33f066/58790aa4-2b5c-4086-ac1d-2a88d482fac1/scratchpad/fix/'
D=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/47375 *')[0]+'/_novas/'
rgb=lambda p:np.array(Image.open(p).convert('RGB'),np.float32)
n=rgb(open(A+'saida_base.txt',encoding='utf-8').read().strip());H,W=n.shape[:2]
m=np.array(Image.open(A+'masc_47375_suave.png').convert('L').resize((W,H)),np.float32)/255
cores=['Bege','Azul-Marinho','Cinza','Grafite','Marrom','Marrom-Rato','Preto']
os.makedirs(A+'previas',exist_ok=True)
# fundo sem o estofado da IA na franja da borda: vem de fora do estofado
def estende(img,p,s):
    p=p.astype(np.float32);a=cv2.GaussianBlur(img*p[...,None],(0,0),s);d=cv2.GaussianBlur(p,(0,0),s)
    r=a/np.maximum(d,1e-4)[...,None];return np.where((p>.5)[...,None],img,np.where((d>2e-3)[...,None],r,img))
fora=cv2.dilate((m>.25).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))==0
sala=estende(n,fora,1.5)
sala+=((~fora)&(m<.98))[...,None]*cv2.GaussianBlur(np.random.default_rng(4).normal(0,9,(H,W)).astype(np.float32),(0,0),.8)[...,None]
dentro=cv2.erode((m>.98).astype(np.uint8),np.ones((5,5),np.uint8))
for c in cores:
    o=rgb(D+c+'_ambiente_sala3_v1.jpg')
    cor=estende(o,dentro>0,1.6)
    out=sala*(1-m[...,None])+cor*m[...,None]
    Image.fromarray(np.clip(out+.5,0,255).astype(np.uint8)).save(A+f'previas/{c}_ambiente_base-x_v1.jpg',quality=95,subsampling=0)
P=lambda c:Image.open(A+f'previas/{c}_ambiente_base-x_v1.jpg')
z=Image.new('RGB',(2800,1480),'white');d=ImageDraw.Draw(z);q=Image.new('RGB',(7*480,3*420),'white');e=ImageDraw.Draw(q)
for k,c in enumerate(cores+['47375']):
    im=P(c) if c!='47375' else Image.open(D+'Bege_ambiente_sala3_v1.jpg').convert('RGB')
    z.paste(im.resize((690,690),Image.LANCZOS),(k%4*700,k//4*740+30));d.text((k%4*700+6,k//4*740+8),c if c!='47375' else '47375 aprovada (Bege)',fill='black')
    if k<7:
        for j,bx in enumerate(((260,1400,880,1720),(1190,1400,1810,1720),(250,1080,870,1500))): q.paste(im.crop(bx).resize((475,int(475*(bx[3]-bx[1])/620)),Image.LANCZOS),(k*480,j*420-(150 if j==2 else 0)+20))
        e.text((k*480+4,4),c,fill='black')
z.save(S+'60504_ambientes.jpg',quality=93);q.save(S+'60504_ambientes_zoom.jpg',quality=94)
t=Image.new('RGB',(2000,1500));
for k,(c,bx) in enumerate((('Bege',(400,1440,900,1540)),('Preto',(400,1440,900,1540)),('Bege',(1190,1430,1690,1530)),('Cinza',(1400,1400,1900,1500)),('Bege',(130+120,1380,750,1480)))): t.paste(P(c).crop(bx).resize((2000,400),Image.LANCZOS).resize((2000,300)),(0,k*300))
t.save(S+'amb_borda.png')
