# ambiente do kit 90289: IA Whisky (65) -> 7 cores locais. Mascara tracada a mao + GrabCut na borda.
import glob,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
src=glob.glob('ia/Whisky_*_v1.png')[0]
W=np.array(Image.open(src).convert('RGB'),np.float32)
# contornos em coordenadas dos recortes ampliados 2x
L=[(176,125),(188,102),(230,88),(500,64),(900,48),(990,56),(1032,76),(1058,116),(1094,292),(1180,306),(1660,371),(1712,378),(1732,397),(1734,440),(1727,960),(1714,993),(1640,1002),(1000,1100),(800,1146),(700,1160),(634,1172),(560,1140),(300,1044),(110,985),(93,970),(52,420),(56,392),(80,376),(130,366),(180,368)]
R=[(716,92),(740,68),(800,53),(900,54),(1500,92),(1548,105),(1562,130),(1556,362),(1630,368),(1668,382),(1682,420),(1680,520),(1646,950),(1636,975),(1560,1010),(1300,1100),(1100,1174),(1000,1165),(960,1155),(700,1105),(300,1030),(150,998),(70,990),(52,975),(40,420),(46,395),(70,380),(130,366),(500,305),(672,288)]
m0=np.zeros((2048,2048),np.uint8)
for P,(ox,oy) in ((L,(80,1020)),(R,(1130,1020))):
    cv2.fillPoly(m0,[np.array([((ox+x/2)*4,(oy+y/2)*4) for x,y in P],np.int32)//1],1,cv2.LINE_8,2)
g=np.full((2048,2048),cv2.GC_BGD,np.uint8)
g[cv2.dilate(m0,np.ones((13,13)))>0]=cv2.GC_PR_BGD
g[m0>0]=cv2.GC_PR_FGD
g[cv2.erode(m0,np.ones((15,15)))>0]=cv2.GC_FGD
cv2.fillPoly(g,[np.array([((80+x/2),(1020+y/2)) for x,y in [(80,300),(173,300),(179,363),(130,361),(80,368)]],np.int32)],cv2.GC_BGD)   # quina entre braco e encosto
cv2.grabCut(W.astype(np.uint8)[...,::-1].copy(),g,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK)
m=np.isin(g,(cv2.GC_FGD,cv2.GC_PR_FGD)).astype(np.uint8)
m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8));m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
al=cv2.GaussianBlur(cv2.resize(cv2.GaussianBlur(cv2.resize(m.astype(np.float32),(4096,4096)),(0,0),5),(2048,2048),interpolation=cv2.INTER_AREA),(0,0),.4)
al=np.clip((al-.5)*1.7+.5,0,1)
Image.fromarray(np.uint8(al*255)).save('previas/masc.png')
lab=lambda x:cv2.cvtColor((x/255).astype(np.float32),cv2.COLOR_RGB2LAB)
tor=lambda l:np.clip(cv2.cvtColor(l.astype(np.float32),cv2.COLOR_LAB2RGB),0,1).astype(np.float32)*255
E=cv2.erode(m,np.ones((9,9)))>0
LW=lab(W);mw=np.median(LW[E],0);print('whisky',mw.round(1))
p70,p99=np.percentile(LW[E][:,0],[70,99.3])
def escura(alvo,k,gg):
    h=np.clip((LW[...,0]-p70)/(p99-p70),0,1)**1.7;Lc=alvo[0]+(LW[...,0]-mw[0])*k+gg*h;Lc=np.where(Lc<6,6-5*np.tanh((6-Lc)/5),Lc)
    c=np.clip((Lc/alvo[0])**.5,.6,1.15)*np.where(LW[...,0]>mw[0],1-.35*np.clip((LW[...,0]-mw[0])/30,0,1),1)
    return tor(np.dstack([np.clip(Lc,0,100),alvo[1]*c,alvo[2]*c]))
def clara(alvo,k):
    d=LW[...,0]-mw[0];Lc=alvo[0]+d*k
    Lc=np.where(Lc>alvo[0],alvo[0]+(97-alvo[0])*np.tanh((Lc-alvo[0])/(97-alvo[0])),Lc)
    c=np.clip(1-.012*d,.7,1.25)
    return tor(np.dstack([Lc,alvo[1]*c,alvo[2]*c]))
out={'Whisky':W,'Nozes':W,'Preto':escura([13,-.1,1.0],.55,14),'Verde':escura([22,-5,8],.7,11),
     'Bege':clara([77,1.5,15],.82),'Branco':clara([80,-.3,2],.82)}
dif=np.array([8.1,-3.1,3.4]);n=LW.copy();w_=np.clip(LW[...,0]/mw[0],0,1.15);c_=np.clip(np.hypot(LW[...,1],LW[...,2])/np.hypot(mw[1],mw[2]),0,1.15)
n[...,0]+=dif[0]*w_*.9;n[...,1]+=dif[1]*c_;n[...,2]+=dif[2]*c_;out['Camel']=tor(n)
def estende(img,p,s):
    p=p.astype(np.float32);a=cv2.GaussianBlur(img*p[...,None],(0,0),s);q=cv2.GaussianBlur(p,(0,0),s)
    r=a/np.maximum(q,1e-4)[...,None];return np.where((p>.5)[...,None],img,np.where((q>2e-3)[...,None],r,img))
dentro=cv2.erode((al>.98).astype(np.uint8),np.ones((3,3)))>0
CS=['Bege','Whisky','Camel','Nozes','Branco','Preto','Verde']
for c in CS:
    o=W if c in('Whisky','Nozes') else W*(1-al[...,None])+estende(out[c],dentro,1.2)*al[...,None]
    Image.fromarray(np.uint8(np.clip(o+.5,0,255))).save(f'previas/{c}_ambiente_kit_base-madeira_v1.jpg',quality=95,subsampling=0)
F=ImageFont.truetype('arialbd.ttf',34)
z=Image.new('RGB',(3200,1700),'white');D=ImageDraw.Draw(z);q=Image.new('RGB',(1960,4*700),'white')
for k,c in enumerate(CS):
    a=Image.open(f'previas/{c}_ambiente_kit_base-madeira_v1.jpg');x,y=k%4*800,k//4*850
    z.paste(a.resize((792,792),Image.LANCZOS),(x+4,y+50));D.text((x+14,y+8),c,font=F,fill='black')
    q.paste(a.crop((80,1000,2040,1700)),(0,0)) if False else None
for k,c in enumerate(['Bege','Branco','Preto','Verde']):
    q.paste(Image.open(f'previas/{c}_ambiente_kit_base-madeira_v1.jpg').crop((80,1000,2040,1700)),(0,k*700))
import sys
z.save(sys.argv[1],quality=92);q.save('previas/zoom.jpg',quality=92)
