# ambiente do sofa 90296: IA Whisky (65) -> 7 cores locais. Mascara tracada a mao + GrabCut na borda.
import glob,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
src=glob.glob('ia/Whisky_*_v1.png')[0]
W=np.array(Image.open(src).convert('RGB'),np.float32)
# contorno em coordenadas do recorte ampliado 1,5x
S_=[(131,135),(134,108),(150,88),(180,72),(240,66),(600,50),(1100,31),(1150,32),(1185,44),(1205,66),(1222,110),(1242,183),(1330,186),(1420,195),(1690,224),(1722,232),(1736,250),(1737,300),(1722,604),(1716,614),(1670,624),(1560,641),(1000,745),(620,796),(520,811),(440,790),(150,708),(70,686),(58,668),(31,300),(36,278),(56,260),(100,252),(136,256)]
m0=np.zeros((2048,2048),np.uint8)
cv2.fillPoly(m0,[np.array([((440+x/1.5)*4,(970+y/1.5)*4) for x,y in S_],np.int32)],1,cv2.LINE_8,2)
g=np.full((2048,2048),cv2.GC_BGD,np.uint8)
g[cv2.dilate(m0,np.ones((13,13)))>0]=cv2.GC_PR_BGD
g[m0>0]=cv2.GC_PR_FGD
g[cv2.erode(m0,np.ones((15,15)))>0]=cv2.GC_FGD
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
     'Bege':clara([73,1.5,15],.72),'Branco':clara([77,-.3,2],.72)}
dif=np.array([8.1,-3.1,3.4]);n=LW.copy();w_=np.clip(LW[...,0]/mw[0],0,1.15);c_=np.clip(np.hypot(LW[...,1],LW[...,2])/np.hypot(mw[1],mw[2]),0,1.15)
n[...,0]+=dif[0]*w_*.9;n[...,1]+=dif[1]*c_;n[...,2]+=dif[2]*c_;out['Camel']=tor(n)
def estende(img,p,s):
    p=p.astype(np.float32);a=cv2.GaussianBlur(img*p[...,None],(0,0),s);q=cv2.GaussianBlur(p,(0,0),s)
    r=a/np.maximum(q,1e-4)[...,None];return np.where((p>.5)[...,None],img,np.where((q>2e-3)[...,None],r,img))
dentro=cv2.erode((al>.98).astype(np.uint8),np.ones((3,3)))>0
CS=['Bege','Whisky','Camel','Nozes','Branco','Preto','Verde']
for c in CS:
    o=W if c in('Whisky','Nozes') else W*(1-al[...,None])+estende(out[c],dentro,1.2)*al[...,None]
    Image.fromarray(np.uint8(np.clip(o+.5,0,255))).save(f'previas/{c}_ambiente_base-madeira_v1.jpg',quality=95,subsampling=0)
F=ImageFont.truetype('arialbd.ttf',34)
z=Image.new('RGB',(3200,1700),'white');D=ImageDraw.Draw(z);q=Image.new('RGB',(1320,4*700),'white')
for k,c in enumerate(CS):
    a=Image.open(f'previas/{c}_ambiente_base-madeira_v1.jpg');x,y=k%4*800,k//4*850
    z.paste(a.resize((792,792),Image.LANCZOS),(x+4,y+50));D.text((x+14,y+8),c,font=F,fill='black')
    q.paste(a.crop((380,900,1700,1600)),(0,0)) if False else None
for k,c in enumerate(['Bege','Branco','Preto','Verde']):
    q.paste(Image.open(f'previas/{c}_ambiente_base-madeira_v1.jpg').crop((380,900,1700,1600)),(0,k*700))
import sys
z.save(sys.argv[1],quality=92);q.save('previas/zoom.jpg',quality=92)
