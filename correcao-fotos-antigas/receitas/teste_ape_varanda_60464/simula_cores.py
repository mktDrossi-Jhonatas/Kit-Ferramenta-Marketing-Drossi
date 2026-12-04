# Simulacao rapida de cores na ape com varanda (so para avaliar contraste, nao e arte final)
import glob,os,numpy as np,cv2
from PIL import Image,ImageDraw
S='C:/Users/USER/AppData/Local/Temp/claude/24e6ce73db33f066/58790aa4-2b5c-4086-ac1d-2a88d482fac1/scratchpad/fix/'
n=np.array(Image.open(S+'ape.png').convert('RGB'));H,W=n.shape[:2]
pl=np.float32([(584,1115),(588,1105),(622,1098),(640,1099),(635,995),(640,975),(655,966),(965,948),(992,952),(1012,975),(1032,1066),(1330,1115),(1346,1120),(1350,1135),(1345,1405),(1340,1414),(1295,1422),(940,1505),(872,1520),(862,1516),(605,1385),(599,1375)])
m=np.zeros((H*2,W*2),np.uint8);cv2.fillPoly(m,[np.int32(pl*2)],255,cv2.LINE_AA);m=cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA)
g=np.full((H,W),cv2.GC_BGD,np.uint8);e=cv2.erode((m>127).astype(np.uint8),np.ones((15,15)));dl=cv2.dilate((m>127).astype(np.uint8),np.ones((11,11)))
g[dl>0]=cv2.GC_PR_BGD;g[m>127]=cv2.GC_PR_FGD;g[e>0]=cv2.GC_FGD
b=np.zeros((1,65));f=np.zeros((1,65));cv2.grabCut(n[...,::-1].copy(),g,None,b,f,3,cv2.GC_INIT_WITH_MASK)
m=((g==1)|(g==3)).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5)));m=cv2.medianBlur(m*255,9).astype(np.float32)/255;m=cv2.GaussianBlur(m,(0,0),1.1)
Image.fromarray(np.uint8(m*255)).save(S+'ape_masc.png');print('area %',round(m.mean()*100,1))
lab=cv2.cvtColor(np.float32(n)/255,cv2.COLOR_RGB2LAB)
alvo={'Bege':None,'Azul-Marinho':(26,1.8,-15),'Cinza':(50,1.6,-2),'Grafite':(30,.8,2.4),'Marrom':(21,4.4,7),'Marrom-Rato':(50,3.3,10.3),'Preto':(20,0,0)}
dentro=m>.95;L0=np.median(lab[...,0][dentro])
parede2=lab[700:930,700:960].reshape(-1,3).mean(0);print('parede Lab',np.round(parede2,1))
im=Image.new('RGB',(2800,1480),'white');d=ImageDraw.Draw(im);P={}
for k,(c,a) in enumerate(alvo.items()):
    o=n.astype(np.float32)
    if a:
        x=lab.copy();e=x[...,0]-L0
        gan=.42 if a[0]<40 else .75
        x[...,0]=np.clip(a[0]+e*gan,2,97)
        q=.5+.5*np.clip(x[...,0]/max(a[0],1),.4,1.3);x[...,1]=a[1]*q;x[...,2]=a[2]*q
        o=o*(1-m[...,None])+cv2.cvtColor(x,cv2.COLOR_LAB2RGB).clip(0,1)*255*m[...,None]
        L=a
    else: L=tuple(np.median(lab[dentro],0))
    dE=float(np.linalg.norm(np.array(L)-parede2));print(c,'Lab',np.round(L,1),'contraste com a parede dE',round(dE,1),'dL',round(L[0]-parede2[0],1))
    P[c]=Image.fromarray(np.uint8(o.clip(0,255)));im.paste(P[c].resize((690,690),Image.LANCZOS),(k%4*700,k//4*740+30));d.text((k%4*700+6,k//4*740+8),f'{c}  (dE parede {dE:.0f})'+('  - IA' if c=='Bege' else '  - simulacao'),fill='black')
A=os.path.expanduser('~/Desktop/Projeto/Kit-Ferramenta-Marketing-Drossi/correcao-fotos-antigas/receitas/ambiente_sala90003_60464/previas/Bege_ambiente_base-x_v1.jpg')
at=Image.open(A).convert('RGB');im.paste(at.resize((690,690),Image.LANCZOS),(2100,770));d.text((2106,748),'SALA ATUAL da 60464 (na final)',fill='black');im.save(S+'60464_ape_cores.jpg',quality=92)
