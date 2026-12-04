# 96094: 6 cores a partir do Bege aprovado; tom e contraste medidos nas fotos PU aprovadas da 91467. Local.
import glob,sys,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
M='W:/2026/Dmov/Corre*Fotos/Marisa/'
d=lambda r:glob.glob(M+r+' *')[0]+'/_novas/'
ler=lambda p:np.array(Image.open(p).convert('RGB').resize((2048,2048),Image.LANCZOS),np.float32)
cz=lambda p:np.array(Image.open(p).convert('L').resize((2048,2048)),np.float32)/255
lab=lambda x:cv2.cvtColor((x/255).astype(np.float32),cv2.COLOR_RGB2LAB)
tor=lambda l:np.clip(cv2.cvtColor(l.astype(np.float32),cv2.COLOR_LAB2RGB),0,1)*255
MK={'frente45':'marisa-25___novas_Bege_frente45_2k_XHQmcx_banco_v2.jpg','costas45':'marisa-25___novas_Bege_costas45_2k_3pMntm_banco_v1.jpg'}
CS=['Whisky','Camel','Nozes','Branco','Preto','Verde']
Q=[5,15,50,90,99]
for t in MK:
    base=ler(f'previas/Bege_{t}.jpg');L=lab(base)
    m=cz(f'../../data/mascaras/{MK[t]}.png')
    el=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,el(25))          # fecha a fresta da costura entre braco e encosto
    m=cv2.GaussianBlur(cv2.dilate(m,el(3)),(0,0),.6)      # cobre o filete claro da borda
    # filete que sobra fora da mascara: entra o que ainda tem a cor quente do bege (o fundo e neutro)
    quente=np.clip((L[...,2]-3.5)/3,0,1)
    m=np.maximum(m,cv2.GaussianBlur(cv2.dilate(m,el(11)),(0,0),.6)*quente)
    # so os pes (escuros e neutros) ficam de fora; sombra do estofado e quente e entra na cor
    perna=((L[...,0]<40)&(L[...,2]<5.5)).astype(np.uint8)
    perna=cv2.morphologyEx(perna,cv2.MORPH_OPEN,el(5))
    m=m*(1-cv2.GaussianBlur(cv2.dilate(perna,el(3)).astype(np.float32),(0,0),.6))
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
        o=base*(1-m[...,None])+ext(novo)*m[...,None]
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
z=Image.new('RGB',(1800,3*700),'white')
for k,c in enumerate(['Preto','Whisky','Branco']):
    z.paste(Image.open(f'previas/{c}_frente45.jpg').crop((1000,850,1900,1550)),(0,k*700));z.paste(Image.open(f'previas/{c}_costas45.jpg').crop((200,350,1100,1050)),(900,k*700))
z.save('previas/zoom.jpg',quality=92)
