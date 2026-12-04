# 90889: 6 cores a partir do Bege aprovado; tom e contraste medidos nas fotos PU aprovadas da 91467. Local.
import glob,sys,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
M='W:/2026/Dmov/Corre*Fotos/Marisa/'
d=lambda r:glob.glob(M+r+' *')[0]+'/_novas/'
ler=lambda p:np.array(Image.open(p).convert('RGB').resize((2048,2048),Image.LANCZOS),np.float32)
cz=lambda p:np.array(Image.open(p).convert('L').resize((2048,2048)),np.float32)/255
lab=lambda x:cv2.cvtColor((x/255).astype(np.float32),cv2.COLOR_RGB2LAB)
tor=lambda l:np.clip(cv2.cvtColor(l.astype(np.float32),cv2.COLOR_LAB2RGB),0,1)*255
N=d('90889')
SRC={'frente45':'largura_v1','costas45':'runJn8g57_v1'}
def masc(b):
    L=lab(b);m=((L[...,2]>4)&(L[...,0]>30)).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    n,l,st,_=cv2.connectedComponentsWithStats(m);m=np.isin(l,[i for i in range(1,n) if st[i,4]>4000 and st[i,1]<1500]).astype(np.uint8)
    n,l,st,_=cv2.connectedComponentsWithStats(1-m);m|=np.isin(l,[i for i in range(1,n) if st[i,4]<1200]).astype(np.uint8)
    # filete de estofado junto da barra (sombra): ainda quente, o ferro e neutro
    perto=cv2.dilate(m,np.ones((31,31),np.uint8))
    m|=((L[...,2]>2.2)&(L[...,0]>14)&(perto>0)).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
    s=cv2.resize(m.astype(np.float32),(4096,4096),interpolation=cv2.INTER_LINEAR)
    s=(cv2.GaussianBlur(s,(0,0),3)>.5).astype(np.float32)
    return cv2.resize(s,(2048,2048),interpolation=cv2.INTER_AREA)
MK=['frente45','costas45']
CS0=0
CS=['Whisky','Camel','Nozes','Branco','Preto','Verde']
Q=[5,15,50,90,99]
for t in MK:
    base=ler(N+f'Bege_{t}_pe-ferro-alta_{SRC[t]}.png');L=lab(base)
    Image.fromarray(np.uint8(base)).save(f'previas/Bege_{t}.jpg',quality=95,subsampling=0)
    m=masc(base)
    Image.fromarray(np.uint8(m*255)).save(f'previas/masc_{t}.png')
    # ferro: contorno liso, recolocado por cima com os pixels originais
    f0=((L[...,0]<34)&(np.hypot(L[...,1],L[...,2])<7)).astype(np.uint8)
    f0=cv2.morphologyEx(f0,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    n_,l_,st_,_=cv2.connectedComponentsWithStats(f0);f0=np.isin(l_,[i for i in range(1,n_) if st_[i,4]>1500]).astype(np.float32)
    f4=cv2.resize(f0,(4096,4096),interpolation=cv2.INTER_LINEAR);f4=(cv2.GaussianBlur(f4,(0,0),4)>.5).astype(np.float32)
    if t=='frente45':
        P=lambda pts:(np.array(pts,np.float32)*2).round().astype(np.int32)
        cv2.fillPoly(f4,[P([(262,855),(776,1042),(776,1070),(279,887),(262,889)])],0)
        cv2.fillPoly(f4,[P([(274,927),(735,1105),(735,1126),(274,947)])],0)
        cv2.fillPoly(f4,[P([(258,893),(279,887.5),(440,946.5),(774,1071),(781,1077),(762,1102),(735,1103),(440,990),(272,925),(258,925)])],1)
    if t=='costas45':
        P=lambda pts:(np.array(pts,np.float32)*2).round().astype(np.int32)
        cv2.fillPoly(f4,[P([(1209,1050),(1779,860),(1779,880),(1630,928),(1325,1031),(1209,1069)])],0)
        cv2.fillPoly(f4,[P([(1250,1105),(1370,1063),(1630,972),(1762,927),(1762,948),(1250,1127)])],0)
        cv2.fillPoly(f4,[P([(1198,1076),(1209,1069.5),(1325,1031),(1630,928),(1779,880),(1800,886),(1801,915),(1762,926),(1630,971),(1370,1062),(1245,1105),(1198,1105)])],1)
    fr=cv2.resize(f4,(2048,2048),interpolation=cv2.INTER_AREA)[...,None]
    Image.fromarray(np.uint8(fr[...,0]*255)).save(f'previas/ferro_{t}.png')
    E=cv2.erode((m>.95).astype(np.uint8),np.ones((9,9)))>0
    qs=np.percentile(L[...,0][E],Q)
    nuc=cv2.erode((m>.9).astype(np.uint8),np.ones((5,5))).astype(np.float32)
    ext=lambda x:np.where(nuc[...,None]>0,x,cv2.GaussianBlur(x*nuc[...,None],(0,0),3)/np.maximum(cv2.GaussianBlur(nuc,(0,0),3),1e-3)[...,None])
    mr=cz(f'../base-x_pu_91467/previas/m92020_{t}.png');Er=cv2.erode((mr>.9).astype(np.uint8),np.ones((15,15)))>0
    for c in CS:
        R=lab(ler(d('91467')+f'{c}_{t}_base-x_v1.jpg'))
        if c in('Whisky','Camel','Nozes'):
            own=glob.glob(f'../../data/mascaras/marisa-14__*Whisky_{t}*.png') if False else []
        v=R[Er];v=v[np.ptp(v,1)>=0]
        qr=np.percentile(v[:,0],Q);ab=np.median(v[:,1:],0)
        xs=np.r_[0,qs,100];ys=np.r_[min(qr[0]*.6,6),qr,min(100,qr[-1]+(100-qs[-1])*.8)]
        n=L.copy();n[...,0]=np.interp(L[...,0],xs,ys)
        rel=np.clip(n[...,0]/max(qr[2],8),.55,1.15)**.5
        sheen=1-.35*np.clip((n[...,0]-qr[2])/30,0,1)
        n[...,1]=ab[0]*rel*sheen+(L[...,1]-np.median(L[E][:,1]))*.3
        n[...,2]=ab[1]*rel*sheen+(L[...,2]-np.median(L[E][:,2]))*.3
        novo=tor(n)
        if t=='frente45':
            pol=np.zeros((2048,2048),np.uint8)
            cv2.fillPoly(pol,[np.array([(262,625),(771,757),(782,1330),(262,1150)],np.int32)],1)
            w_=((pol>0)&(m>.9)&(fr[...,0]<.05)).astype(np.float32)
            LB=lab(novo);Ln=LB[...,0]
            low=cv2.GaussianBlur(Ln*w_,(0,0),22)/np.maximum(cv2.GaussianBlur(w_,(0,0),22),1e-3)
            alvo=np.percentile(Ln[w_>0],85)
            suave=cv2.GaussianBlur(pol.astype(np.float32),(0,0),6)*m
            LB[...,0]=np.clip(Ln+np.maximum(alvo-low,0)*.75*suave,0,100)
            novo=tor(LB)
        o=base*(1-m[...,None])+ext(novo)*m[...,None]
        o=o*(1-fr)+base*fr
        Image.fromarray(np.uint8(o.clip(0,255)+.5)).save(f'previas/{c}_{t}.jpg',quality=95,subsampling=0)
        if t=='frente45': print(c,'ref L',qr.round(0),'ab',ab.round(1))
F=ImageFont.truetype('arialbd.ttf',34);S=600
CS=['Bege','Whisky','Camel','Nozes','Branco','Preto','Verde']
im=Image.new('RGB',(4*S,4*(S+50)),'white');D=ImageDraw.Draw(im)
for k,c in enumerate(CS):
    x,y=(k%2)*2*S,(k//2)*(S+50);D.text((x+20,y+8),c,font=F,fill='black')
    for j,t in enumerate(MK): im.paste(Image.open(f'previas/{c}_{t}.jpg').resize((S,S),Image.LANCZOS),(x+j*S,y+50))
    D.rectangle((x,y,x+2*S-1,y+S+49),outline=(190,190,190),width=2)
im.save(sys.argv[1],quality=92)
