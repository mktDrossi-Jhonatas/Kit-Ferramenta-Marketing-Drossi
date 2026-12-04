# 90296: estofado PU (final da 92034) sobre a base de madeira da 112056 (frente) e 90049 (costas). Local, sem credito.
import glob,sys,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
M='W:/2026/Dmov/Corre*Fotos/Marisa/'
d=lambda r:glob.glob(M+r+' *')[0]+'/_novas/'
ler=lambda p:np.array(Image.open(p).convert('RGB').resize((2048,2048),Image.LANCZOS),np.float32)
cinza=lambda p:np.array(Image.open(p).convert('L').resize((2048,2048)),np.float32)/255
el=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
msk=lambda i,f:cinza(f'../../data/mascaras/{i}___novas_{f}.png')
CS=['Bege','Whisky','Camel','Nozes','Branco','Preto','Verde']
SRC={'frente45':{'Bege':'Bege_frente45_aberto_runJn0SNi_1_v1.png','Whisky':'Whisky_frente45_aberto_runWmfndx_1_v1.png','Branco':'Branco_frente45_recolor_rcmx3l_v1.jpg','Preto':'Preto_frente45_recolor_rcmx3m_v1.jpg','Verde':'Verde_frente45_recolor_rcmx3m_v1.jpg','Camel':'Camel_frente45_whisky_v2.jpg','Nozes':'Nozes_frente45_whisky_v1.png'},
 'costas45':{'Bege':'Bege_costas45_aberto_run85rdKs_1_v1.png','Whisky':'Whisky_costas45_aberto_runkP65yg_1_v1.png','Branco':'Branco_costas45_recolor_rcmx3l_v1.jpg','Preto':'Preto_costas45_recolor_rcmx3m_v2.jpg','Verde':'Verde_costas45_recolor_rcmx3m_v2.jpg','Camel':'Camel_costas45_whisky_v2.jpg','Nozes':'Nozes_costas45_whisky_v1.png'}}
B={'frente45':('112056','marisa-35','Bege_frente45_2k_m1LpgZ_v1.png'),'costas45':('90049','marisa-6','Bege_costas45_elisa92734_lisa_v1.png')}
for t in ('frente45','costas45'):
    r,i,f=B[t];base=ler(d(r)+f);mb=msk(i,f)
    lab=cv2.cvtColor(base/255,cv2.COLOR_RGB2LAB)
    pau=((lab[...,2]>22)&(lab[...,0]<80)&(mb<.5)).astype(np.uint8)
    pau=cv2.morphologyEx(pau,cv2.MORPH_OPEN,el(3))>0
    for c in CS:
        cor=ler(d('92034')+SRC[t][c])
        m=msk('marisa-13',SRC[t]['Whisky' if c in('Whisky','Camel','Nozes') else 'Bege'])
        if t=='costas45':
            # o estofado da 92034 termina uns 30 px acima do da base de madeira: alonga so a faixa de baixo
            ref=msk('marisa-13',SRC[t]['Bege'])>.5
            xs=np.array([x for x in range(150,1950,10) if ref[:,x].any() and (mb[:,x]>.5).any()])
            f0=np.array([np.where(ref[:,x])[0].max() for x in xs],float)
            dl=np.array([np.where(mb[:,x]>.5)[0].max() for x in xs])-f0
            ok=(dl>10)&(dl<50);cf=np.polyfit(xs[ok],dl[ok],2)
            X=np.arange(2048,dtype=np.float32)
            fim=cv2.GaussianBlur(np.interp(X,xs,f0).astype(np.float32).reshape(1,-1),(0,0),3).ravel()-3
            dlt=np.clip(np.polyval(cf,np.clip(X,xs[ok].min(),xs[ok].max())),0,45).astype(np.float32)+1
            yy,xx=np.mgrid[0:2048,0:2048].astype(np.float32)
            y0=fim-170
            my=np.where(yy>y0,y0+(yy-y0)*170/(170+dlt),yy).astype(np.float32)
            cor=cv2.remap(cor,xx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
            m=cv2.remap(np.where(yy>fim,0,m).astype(np.float32),xx,my,cv2.INTER_LINEAR)
        zona=cv2.dilate((np.maximum(mb,m)>.02).astype(np.uint8),el(13))>0
        suja=zona&~(cv2.dilate(pau.astype(np.uint8),el(3))>0)
        p=(~zona&~pau).astype(np.float32)
        fundo=np.where(suja[...,None],cv2.GaussianBlur(base*p[...,None],(0,0),12)/np.maximum(cv2.GaussianBlur(p,(0,0),12),1e-5)[...,None],base)
        perto=np.zeros_like(m,bool)
        for k in range(1,25): perto|=np.roll(m,k,0)>.5
        achou=np.zeros_like(m,bool)
        for k in range(1,25):
            g=(~achou)&perto&(m<.98)&(~pau)&np.roll(pau,-k,0)
            fundo=np.where(g[...,None],np.roll(base,-(k+3),0),fundo);achou|=g
        o=fundo*(1-m[...,None])+cor*m[...,None]
        if t=='frente45':  # serrilhado no canto esquerdo da travessa: repete a madeira seguindo a inclinacao dela
            dx,dy=70,32
            alvo=np.zeros((2048,2048),np.float32);alvo[1048:1100,245:318]=1
            yy_,xx_=np.mgrid[0:2048,0:2048]; alvo*=(yy_<1064+.372*(xx_-210)-4)
            alvo=cv2.GaussianBlur(alvo*(m<.5),(0,0),1.2)*(1-np.clip((m-.2)/.6,0,1))
            T=np.float32([[1,0,-dx],[0,1,-dy]])
            viz=cv2.warpAffine(o,T,(2048,2048),flags=cv2.INTER_LINEAR)
            o=o*(1-alvo[...,None])+viz*alvo[...,None]
        Image.fromarray(np.uint8(o.clip(0,255)+.5)).save(f'previas/{c}_{t}.jpg',quality=95,subsampling=0)
F=ImageFont.truetype('arialbd.ttf',34);S=600
im=Image.new('RGB',(4*S,4*(S+50)),'white');D=ImageDraw.Draw(im)
for k,c in enumerate(CS):
    x,y=(k%2)*2*S,(k//2)*(S+50);D.text((x+20,y+8),c,font=F,fill='black')
    for j,t in enumerate(('frente45','costas45')): im.paste(Image.open(f'previas/{c}_{t}.jpg').resize((S,S),Image.LANCZOS),(x+j*S,y+50))
    D.rectangle((x,y,x+2*S-1,y+S+49),outline=(190,190,190),width=2)
im.save(sys.argv[1],quality=92)
def z(cs,t,box,n):
    w,h=box[2]-box[0],box[3]-box[1];g=Image.new('RGB',(w,h*len(cs)),'white')
    for k,c in enumerate(cs): g.paste(Image.open(f'previas/{c}_{t}.jpg').crop(box),(0,k*h))
    g.save(n,quality=92)
z(['Bege','Preto','Whisky'],'frente45',(100,850,1950,1550),'previas/zf.jpg')
z(['Bege','Preto','Whisky'],'costas45',(100,850,1950,1550),'previas/zc.jpg')
