# 91380: estofado PU (final da 91467) sobre a base X preta aprovada da 60477. Local, sem credito.
import glob,numpy as np,cv2
from PIL import Image,ImageDraw
M='W:/2026/Dmov/Corre*Fotos/Marisa/'
d=lambda r:glob.glob(M+r+' *')[0]+'/_novas/'
ler=lambda p:np.array(Image.open(p).convert('RGB').resize((2048,2048),Image.LANCZOS),np.float32)
cinza=lambda p:np.array(Image.open(p).convert('L').resize((2048,2048)),np.float32)/255
el=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
CS=['Bege','Whisky','Camel','Nozes','Branco','Preto','Verde']
W92=lambda rel:glob.glob('../../data/mascaras/marisa-14__'+rel.replace('/','_')+'.png')[0]
WH={'frente45':'_novas/Whisky_frente45_aberto_runs3GSCY_1_v1.png','costas45':'_novas/Whisky_costas45_igualada_v1.png'}
for t in ('frente45','costas45'):
    base=ler(d('60477')+f'Bege_{t}_base-preta_v1.jpg')
    mb=cinza(f'../recolor_estudio_basex_60504/m_{t}_suave.png')
    lab=cv2.cvtColor(base/255,cv2.COLOR_RGB2LAB)
    tubo=(lab[...,0]<50)&(mb<.5)
    caixa=np.zeros(mb.shape,bool)  # barra diagonal de tras sob o assento: nao prolongar nem corrigir ali
    if t=='frente45': caixa[1270:1420,845:1030]=True
    for c in CS:
        cor=ler(d('91467')+f'{c}_{t}_base-x_v1.'+('png' if c=='Bege' else 'jpg'))
        m=cinza(W92(WH[t])) if c in('Whisky','Camel','Nozes') else cinza(f'../base-x_pu_91467/previas/m92020_{t}.png')
        zona=cv2.dilate((np.maximum(mb,m)>.02).astype(np.uint8),el(13))>0
        suja=zona&~(cv2.dilate(tubo.astype(np.uint8),el(3))>0)
        p=(~zona&~(cv2.dilate(tubo.astype(np.uint8),el(15))>0)).astype(np.float32)
        fundo=np.where(suja[...,None],cv2.GaussianBlur(base*p[...,None],(0,0),12)/np.maximum(cv2.GaussianBlur(p,(0,0),12),1e-5)[...,None],base)
        perto=np.zeros_like(m,bool)
        for k in range(1,21): perto|=np.roll(m,k,0)>.5
        achou=np.zeros_like(m,bool)
        for k in range(1,21):
            g=(~achou)&perto&(m<.98)&(~tubo)&np.roll(tubo,-k,0)&~caixa
            fundo=np.where(g[...,None],np.roll(base,-(k+2),0),fundo);achou|=g
        o=fundo*(1-m[...,None])+cor*m[...,None]
        # filete dourado da base de origem na juncao com as pernas: limita o amarelo ao do tecido
        lo=cv2.cvtColor(np.float32(o/255).clip(0,1),cv2.COLOR_RGB2LAB)
        junta=(cv2.dilate((np.abs(m-np.roll(m,-7,0))>.3).astype(np.uint8),el(9))>0)&(cv2.dilate(tubo.astype(np.uint8),el(31))>0)&~caixa
        lc=cv2.cvtColor(np.float32(cor/255),cv2.COLOR_RGB2LAB)
        ref=np.percentile(lc[...,2][cv2.erode((m>.99).astype(np.uint8),el(21))>0],60)
        teto=np.where(m>.5,ref,2.0)
        ruim=junta&(lo[...,2]>teto+3)
        escurece=np.clip((teto+3)/np.maximum(lo[...,2],1),.3,1)
        lo[...,2]=np.where(ruim,teto,lo[...,2]);lo[...,1]=np.where(ruim,np.minimum(lo[...,1],np.where(m>.5,lo[...,1],0.5)),lo[...,1])
        lo[...,0]=np.where(ruim&(m<=.5),np.minimum(lo[...,0],20),lo[...,0])
        o=cv2.cvtColor(lo,cv2.COLOR_LAB2RGB)*255
        print(c,t,'px corrigidos',int(ruim.sum()))
        Image.fromarray(np.uint8(o.clip(0,255)+.5)).save(f'previas/{c}_{t}.jpg',quality=95,subsampling=0)
# ambiente: mesma sala; estofado PU da 91467 na sala de base preta da 60477
al=cinza('../ambiente_sala90003_60464/masc_90003_suave.png')
sala0=ler(d('60477')+'Grafite_ambiente_base-preta_v1.jpg')
def estende(img,p,s):
    p=p.astype(np.float32);a=cv2.GaussianBlur(img*p[...,None],(0,0),s);q=cv2.GaussianBlur(p,(0,0),s)
    r=a/np.maximum(q,1e-4)[...,None];return np.where((p>.5)[...,None],img,np.where((q>2e-3)[...,None],r,img))
fora=cv2.dilate((al>.25).astype(np.uint8),el(7))==0
sala=estende(sala0,fora,1.5)
sala+=((~fora)&(al<.98))[...,None]*cv2.GaussianBlur(np.random.default_rng(4).normal(0,9,(2048,2048)).astype(np.float32),(0,0),.8)[...,None]
dentro=cv2.erode((al>.98).astype(np.uint8),np.ones((5,5)))>0
for c in CS:
    cor=ler(d('91467')+f'{c}_ambiente_base-x_v1.jpg')
    o=sala*(1-al[...,None])+estende(cor,dentro,1.6)*al[...,None]
    Image.fromarray(np.uint8(np.clip(o+.5,0,255))).save(f'previas/{c}_ambiente.jpg',quality=95,subsampling=0)
for t in ('frente45','costas45','ambiente'):
    im=Image.new('RGB',(2800,1440),'white');D=ImageDraw.Draw(im)
    for k,c in enumerate(CS):
        im.paste(Image.open(f'previas/{c}_{t}.jpg').resize((700,700),Image.LANCZOS),(k%4*700,k//4*720+20));D.text((k%4*700+8,k//4*720+6),c,fill='black')
    im.save(f'previas/grade_{t}.jpg',quality=92)
B={'frente45':[(260,1160,500,1360),(1180,1370,1420,1570),(1540,1130,1780,1330)],'costas45':[(180,1030,420,1230),(1330,1250,1570,1450),(1760,1050,2000,1250)],'ambiente':[(600,1380,840,1580),(780,1450,1020,1650),(1200,1400,1440,1600)]}
z=Image.new('RGB',(9*360,7*300),'white')
for k,c in enumerate(CS):
    j=0
    for t,bs in B.items():
        a=Image.open(f'previas/{c}_{t}.jpg')
        for b in bs: z.paste(a.crop(b).resize((360,300),Image.LANCZOS),(j*360,k*300));j+=1
z.save('previas/zoom.jpg',quality=92)
