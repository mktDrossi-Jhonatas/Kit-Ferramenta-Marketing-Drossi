# 90282: estofado PU (final da 91467) sobre a base de madeira aprovada da 90003. Local, sem credito.
import glob,sys,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
M='W:/2026/Dmov/Corre*Fotos/Marisa/'
d=lambda r:glob.glob(M+r+' *')[0]+'/_novas/'
ler=lambda p:np.array(Image.open(p).convert('RGB').resize((2048,2048),Image.LANCZOS),np.float32)
cinza=lambda p:np.array(Image.open(p).convert('L').resize((2048,2048)),np.float32)/255
el=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
CS=['Bege','Whisky','Camel','Nozes','Branco','Preto','Verde']
W92=lambda rel:glob.glob('../../data/mascaras/marisa-14__'+rel.replace('/','_')+'.png')[0]
WH={'frente45':'_novas/Whisky_frente45_aberto_runs3GSCY_1_v1.png','costas45':'_novas/Whisky_costas45_igualada_v1.png'}
B={'frente45':'Bege_frente45_2k_xN9FfD_banco_v2.jpg','costas45':'Bege_costas45_2k_fLjoWK_banco_v1.jpg'}
for t in ('frente45','costas45'):
    base=ler(d('90003')+B[t]); mb=cinza(f'../../data/mascaras/marisa-28___novas_{B[t]}.png')
    lab=cv2.cvtColor(base/255,cv2.COLOR_RGB2LAB)
    pau=((lab[...,2]>22)&(lab[...,0]<80)&(mb<.5)).astype(np.uint8)
    pau=cv2.morphologyEx(pau,cv2.MORPH_OPEN,el(3))>0
    for c in CS:
        cor=ler(d('91467')+f'{c}_{t}_base-x_v1.'+('png' if c=='Bege' else 'jpg'))
        m=cinza(W92(WH[t])) if c in('Whisky','Camel','Nozes') else cinza(f'../base-x_pu_91467/previas/m92020_{t}.png')
        zona=cv2.dilate((np.maximum(mb,m)>.02).astype(np.uint8),el(13))>0
        suja=zona&~(cv2.dilate(pau.astype(np.uint8),el(3))>0)
        p=(~zona&~pau).astype(np.float32)
        fundo=np.where(suja[...,None],cv2.GaussianBlur(base*p[...,None],(0,0),12)/np.maximum(cv2.GaussianBlur(p,(0,0),12),1e-5)[...,None],base)
        # sobe a madeira ate o tecido, sem frestas
        perto=np.zeros_like(m,bool)
        for k in range(1,21): perto|=np.roll(m,k,0)>.5
        achou=np.zeros_like(m,bool)
        for k in range(1,21):
            g=(~achou)&perto&(m<.98)&(~pau)&np.roll(pau,-k,0)
            fundo=np.where(g[...,None],np.roll(base,-(k+3),0),fundo);achou|=g
        o=fundo*(1-m[...,None])+cor*m[...,None]
        if t=='frente45':  # risco escuro tracejado no canto esquerdo da travessa: usa a madeira de baixo
            y0,y1,x0,x1=1215,1272,330,470
            L=o@np.float32([.3,.59,.11])
            Lb=np.roll(L,-9,0)
            risco=np.zeros(L.shape,np.uint8)
            risco[y0:y1,x0:x1]=((L<Lb-14)&(m<.6))[y0:y1,x0:x1]
            risco=cv2.dilate(risco,el(3))>0
            o=np.where(risco[...,None],np.roll(o,-9,0),o)
        Image.fromarray(np.uint8(o.clip(0,255)+.5)).save(f'previas/{c}_{t}.jpg',quality=95,subsampling=0)
# ambiente: sala da 90003 + estofado PU da 91467 (mesma mascara)
al=cinza('../ambiente_sala90003_60464/masc_90003_suave.png')
sala0=ler(d('90003')+'Grafite_ambiente_sala_v1.jpg')
def estende(img,p,s):
    p=p.astype(np.float32);a=cv2.GaussianBlur(img*p[...,None],(0,0),s);q=cv2.GaussianBlur(p,(0,0),s)
    r=a/np.maximum(q,1e-4)[...,None];return np.where((p>.5)[...,None],img,np.where((q>2e-3)[...,None],r,img))
dentro=cv2.erode((al>.98).astype(np.uint8),np.ones((5,5)))>0
for c in CS:
    cor=ler(d('91467')+f'{c}_ambiente_base-x_v1.jpg')
    o=sala0*(1-al[...,None])+estende(cor,dentro,1.6)*al[...,None]
    Image.fromarray(np.uint8(np.clip(o+.5,0,255))).save(f'previas/{c}_ambiente.jpg',quality=95,subsampling=0)
# folhas
F=ImageFont.truetype('arialbd.ttf',34);S=600
im=Image.new('RGB',(4*S,4*(S+50)),'white');D=ImageDraw.Draw(im)
for k,c in enumerate(CS):
    x,y=(k%2)*2*S,(k//2)*(S+50);D.text((x+20,y+8),c,font=F,fill='black')
    for j,t in enumerate(('frente45','costas45')): im.paste(Image.open(f'previas/{c}_{t}.jpg').resize((S,S),Image.LANCZOS),(x+j*S,y+50))
    D.rectangle((x,y,x+2*S-1,y+S+49),outline=(190,190,190),width=2)
S_='C:/Users/USER/AppData/Local/Temp/claude/24e6ce73db33f066/58790aa4-2b5c-4086-ac1d-2a88d482fac1/scratchpad/'
im.save(S_+'90282_todas_as_cores.jpg',quality=92)
z=Image.new('RGB',(6*500,4*400),'white')
Q={'frente45':[(260,1020,660,1340),(1050,1320,1450,1640),(1450,1000,1850,1320)],'costas45':[(130,880,530,1200),(1250,1200,1650,1520),(1650,900,2050,1220)]}
for k,c in enumerate(['Bege','Preto','Branco','Whisky']):
    j=0
    for t,bs in Q.items():
        a=Image.open(f'previas/{c}_{t}.jpg')
        for b in bs: z.paste(a.crop(b).resize((500,400),Image.LANCZOS),(j*500,k*400));j+=1
z.save('previas/zoom.jpg',quality=92)
