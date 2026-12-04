# ambientes 91467: sala aprovada da 60464 + estofado PU (IA Whisky e Bege) pela mascara; demais cores locais
import glob,numpy as np,cv2
from PIL import Image,ImageDraw
M='W:/2026/Dmov/Corre*Fotos/Marisa/'
d=lambda r:glob.glob(M+r+' *')[0]+'/_novas/'
rgb=lambda p:np.array(Image.open(p).convert('RGB').resize((2048,2048),Image.LANCZOS),np.float32)
sala0=rgb(d('60464')+'Grafite_ambiente_base-x_v1.jpg')
al=np.array(Image.open('../ambiente_sala90003_60464/masc_90003_suave.png').convert('L').resize((2048,2048)),np.float32)/255
g=lambda i:cv2.cvtColor(i/255,cv2.COLOR_RGB2GRAY)
def estende(img,p,s):
    p=p.astype(np.float32);a=cv2.GaussianBlur(img*p[...,None],(0,0),s);q=cv2.GaussianBlur(p,(0,0),s)
    r=a/np.maximum(q,1e-4)[...,None];return np.where((p>.5)[...,None],img,np.where((q>2e-3)[...,None],r,img))
def ler(c):
    ia=rgb(glob.glob(d('91467')+f'{c}_ambiente_2k_sala_*_v1.png')[0])
    # alinha pela sala em volta (fora da poltrona)
    anel=np.uint8((cv2.dilate((al>.02).astype(np.uint8),np.ones((15,15)))==0)*255);anel[:700]=0;anel[1900:]=0
    w=np.eye(2,3,dtype=np.float32)
    cc,w=cv2.findTransformECC(g(sala0),g(ia),w,cv2.MOTION_AFFINE,(3,100,1e-6),anel,5)
    print(c,'ecc',round(cc,4),np.round(w,3).tolist())
    return cv2.warpAffine(ia,w,(2048,2048),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
W=ler('Whisky');B=ler('Bege')
E=cv2.erode((al>.99).astype(np.uint8),np.ones((9,9)))>0
lab=lambda x:cv2.cvtColor((x/255).astype(np.float32),cv2.COLOR_RGB2LAB)
tor=lambda l:np.clip(cv2.cvtColor(l.astype(np.float32),cv2.COLOR_LAB2RGB),0,1).astype(np.float32)*255
LW=lab(W);mw=np.median(LW[E],0);LB=lab(B);mb=np.median(LB[E],0);print('IA whisky',mw.round(1),'IA bege',mb.round(1))
def escura(alvo,k,gg):
    p70,p99=np.percentile(LW[E][:,0],[70,99.3]);h=np.clip((LW[...,0]-p70)/(p99-p70),0,1)**1.7;L=alvo[0]+(LW[...,0]-mw[0])*k+gg*h;L=np.where(L<6,6-5*np.tanh((6-L)/5),L)
    c=np.clip((L/alvo[0])**.5,.6,1.15)*np.where(LW[...,0]>mw[0],1-.35*np.clip((LW[...,0]-mw[0])/30,0,1),1)
    return tor(np.dstack([np.clip(L,0,100),alvo[1]*c,alvo[2]*c]))
out={'Whisky':W,'Nozes':W,'Preto':escura([15,-.3,1.8],.7,15),'Verde':escura([23,-4.6,9],.8,11)}
dif=np.array([8.1,-3.1,3.4]);n=LW.copy();w_=np.clip(LW[...,0]/mw[0],0,1.15);c_=np.clip(np.hypot(LW[...,1],LW[...,2])/np.hypot(mw[1],mw[2]),0,1.15)
n[...,0]+=dif[0]*w_*.9;n[...,1]+=dif[1]*c_;n[...,2]+=dif[2]*c_;out['Camel']=tor(n)
out['Bege']=B
br=LB.copy();br[...,0]=LB[...,0]+(100-LB[...,0])*.04;br[...,1]=LB[...,1]*.15-.35;br[...,2]=LB[...,2]*.2+.5;out['Branco']=tor(br)
fora=cv2.dilate((al>.25).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))==0
sala=estende(sala0,fora,1.5)
sala+=((~fora)&(al<.98))[...,None]*cv2.GaussianBlur(np.random.default_rng(4).normal(0,9,(2048,2048)).astype(np.float32),(0,0),.8)[...,None]
dentro=cv2.erode((al>.98).astype(np.uint8),np.ones((5,5)))>0
CS=['Bege','Whisky','Camel','Nozes','Branco','Preto','Verde']
for c in CS:
    o=sala*(1-al[...,None])+estende(out[c],dentro,1.6)*al[...,None]
    Image.fromarray(np.uint8(np.clip(o+.5,0,255))).save(f'previas/{c}_ambiente.jpg',quality=95,subsampling=0)
z=Image.new('RGB',(2800,1480),'white');D=ImageDraw.Draw(z);q=Image.new('RGB',(1900,4*620),'white')
for k,c in enumerate(CS):
    a=Image.open(f'previas/{c}_ambiente.jpg');z.paste(a.resize((690,690),Image.LANCZOS),(k%4*700,k//4*740+30));D.text((k%4*700+6,k//4*740+8),c,fill='black')
    q.paste(a.crop((570,1070,1400,1650)).resize((950,663),Image.LANCZOS).crop((0,0,950,620)),(k%2*950,k//2*620))
z.save('previas/grade.jpg',quality=92);q.save('previas/zoom.jpg',quality=92)
for c in ('Whisky','Bege'):
    Image.fromarray(np.uint8(np.clip(out[c],0,255))).save(f'previas/ia_{c}.jpg',quality=93)
