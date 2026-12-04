# ambientes 96094: sala aprovada da 96222 + PU Whisky (IA) pela mascara; demais cores locais
import glob,numpy as np,cv2
from PIL import Image,ImageDraw
M='W:/2026/Dmov/Corre*Fotos/Marisa/'
d=lambda r:glob.glob(M+r+' *')[0]+'/_novas/'
rgb=lambda p:np.array(Image.open(p).convert('RGB').resize((2048,2048),Image.LANCZOS),np.float32)
sala0=rgb(d('96222')+'Grafite_ambiente_sala_v1.jpg')
al=np.array(Image.open('../../data/mascaras/marisa-25___novas_Grafite_ambiente_sala_2k_BqFFEK_v5.png.png').convert('L').resize((2048,2048)),np.float32)/255
al=np.clip((cv2.GaussianBlur(al,(0,0),2.6)-.5)*2.6+.5,0,1)   # contorno liso
al0=al.copy()
g=lambda i:cv2.cvtColor(i/255,cv2.COLOR_RGB2GRAY)
def estende(img,p,s):
    p=p.astype(np.float32);a=cv2.GaussianBlur(img*p[...,None],(0,0),s);q=cv2.GaussianBlur(p,(0,0),s)
    r=a/np.maximum(q,1e-4)[...,None];return np.where((p>.5)[...,None],img,np.where((q>2e-3)[...,None],r,img))
ia=rgb(glob.glob(d('96094')+'Whisky_ambiente_2k_sala_*_v1.png')[0])
anel=np.uint8((cv2.dilate((al>.02).astype(np.uint8),np.ones((15,15)))==0)*255);anel[:700]=0;anel[1900:]=0
w=np.eye(2,3,dtype=np.float32)
cc,w=cv2.findTransformECC(g(sala0),g(ia),w,cv2.MOTION_AFFINE,(3,100,1e-6),anel,5)
print('ecc',round(cc,4),np.round(w,3).tolist())
W=cv2.warpAffine(ia,w,(2048,2048),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
lab=lambda x:cv2.cvtColor((x/255).astype(np.float32),cv2.COLOR_RGB2LAB)
tor=lambda l:np.clip(cv2.cvtColor(l.astype(np.float32),cv2.COLOR_LAB2RGB),0,1).astype(np.float32)*255
E=cv2.erode((al>.99).astype(np.uint8),np.ones((9,9)))>0
LW=lab(W)
# pernas/montantes pretos fora da mascara
# montantes: usa os pes originais da sala
p4=np.zeros((2048*4,2048*4),np.uint8)
for a_,b_ in (((1341,1457),(1347,1640)),((1481,1408),(1477,1520))):
    cv2.line(p4,(a_[0]*4,a_[1]*4),(b_[0]*4,b_[1]*4),255,19*4,cv2.LINE_AA)
pm=cv2.resize(p4,(2048,2048),interpolation=cv2.INTER_AREA).astype(np.float32)/255
pm*=(g(sala0)<.22)|(cv2.GaussianBlur((g(sala0)<.22).astype(np.float32),(0,0),1)>.2)
pm=cv2.GaussianBlur(pm.astype(np.float32),(0,0),.7)
al=al*(1-pm)
E=cv2.erode((al>.99).astype(np.uint8),np.ones((9,9)))>0
# tira as manchas de suede (media frequencia), mantendo grao, costuras e sombras
L0=estende(np.dstack([LW[...,0]]*3),E,12)[...,0].astype(np.float32)
fino=L0-cv2.GaussianBlur(L0,(0,0),2.2)
g2=cv2.GaussianBlur(L0,(0,0),2.2)
base=cv2.bilateralFilter(cv2.bilateralFilter(g2,0,7,18),0,5,24)
L1=base+(g2-base)*.3
# mancha redonda na lateral
c=np.zeros((2048,2048),np.uint8);cv2.ellipse(c,(1388,1428),(66,74),0,0,360,255,-1)
yy,xx=np.mgrid[0:2048,0:2048].astype(np.float32)
c2=np.zeros_like(c);cv2.ellipse(c2,(1388,1428),(100,110),0,0,360,255,-1)
an=(c2>0)&(c==0)&(al>.99)
A_=np.c_[xx[an],yy[an],np.ones(an.sum())]
p=cv2.GaussianBlur(c.astype(np.float32)/255,(0,0),14)*(al>.5)
def plana(v):
    l_=cv2.GaussianBlur(v,(0,0),5);co=np.linalg.lstsq(A_,l_[an],rcond=None)[0]
    return v+(co[0]*xx+co[1]*yy+co[2]-l_)*p
L1=plana(L1)
LW[...,0]=np.where(E|(al>.5),L1+fino,LW[...,0])
for ch in (1,2): LW[...,ch]=plana(LW[...,ch])
W=np.where((al>.5)[...,None],tor(LW),W)
Q=[1,10,35,65,90,99];qw=np.percentile(LW[E][:,0],Q);mw=np.median(LW[E],0)
# alvos: as cores aprovadas no ambiente da 91467 (mesmo PU)
a2=np.array(Image.open('../ambiente_sala90003_60464/masc_90003_suave.png').convert('L').resize((2048,2048)))
E2=cv2.erode((a2>250).astype(np.uint8),np.ones((9,9)))>0
out={'Whisky':W,'Nozes':W}
for c in ['Bege','Camel','Branco','Preto','Verde']:
    T=lab(rgb(d('91467')+f'{c}_ambiente_base-x_v1.jpg'))[E2];qt=np.percentile(T[:,0],Q);mt=np.median(T,0)
    kl,piso={'Bege':(.8,0),'Camel':(1.0,0),'Branco':(.72,0),'Preto':(.6,5),'Verde':(.75,7)}[c]
    n=LW.copy();L={'Bege':60,'Camel':50,'Branco':77,'Preto':13,'Verde':19}[c]+(LW[...,0]-mw[0])*kl
    if piso: L=np.where(L<piso,piso-4*np.tanh((piso-L)/4),L)
    n[...,0]=np.where(L>88,88+9*np.tanh((L-88)/9),L)
    k=np.clip(np.hypot(mt[1],mt[2])/np.hypot(mw[1],mw[2]),.12,1)
    n[...,1]=mt[1]+(LW[...,1]-mw[1])*k;n[...,2]=mt[2]+(LW[...,2]-mw[2])*k
    if c=='Camel':  # receita da 91467: deslocamento a partir do Whisky
        n=LW.copy();w_=np.clip(LW[...,0]/mw[0],0,1.15);c_=np.clip(np.hypot(LW[...,1],LW[...,2])/np.hypot(mw[1],mw[2]),0,1.15)
        n[...,0]+=7.3*w_;n[...,1]+=-3.1*c_;n[...,2]+=3.4*c_
    if c=='Verde': n[...,1:]*=1.2
    if c=='Bege': n[...,0]=np.where(n[...,0]>76,76+10*np.tanh((n[...,0]-76)/12),n[...,0]); n[...,2]*=.98; n[...,1]+=1.6
    out[c]=tor(n)
# Bege: geracao propria da IA
ib=rgb(glob.glob(d('96094')+'Bege_ambiente_2k_sala_*_v1.png')[0])
wb=np.eye(2,3,dtype=np.float32)
cc,wb=cv2.findTransformECC(g(sala0),g(ib),wb,cv2.MOTION_AFFINE,(3,100,1e-6),anel,5)
print('ecc bege',round(cc,4))
out['Bege']=cv2.warpAffine(ib,wb,(2048,2048),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
fora=cv2.dilate((al>.25).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))==0
sala=estende(sala0,fora,1.5)
sala+=((~fora)&(al<.98))[...,None]*cv2.GaussianBlur(np.random.default_rng(4).normal(0,9,(2048,2048)).astype(np.float32),(0,0),.8)[...,None]
dentro=cv2.erode((al>.98).astype(np.uint8),np.ones((5,5)))>0
CS=['Bege','Whisky','Camel','Nozes','Branco','Preto','Verde']
for c in CS:
    o=sala*(1-al[...,None])+estende(out[c],dentro,1.6)*al[...,None]
    Image.fromarray(np.uint8(np.clip(o+.5,0,255))).save(f'previas/{c}_ambiente.jpg',quality=95,subsampling=0)
# cores geradas pela IA: entra a geracao inteira em volta da poltrona (borda e pes dela)
m=cv2.morphologyEx(np.uint8((al0>.5)*255),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(61,61)))
m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25)))
m=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),4)[...,None]
Bia=out['Bege']
for c,src in (('Bege',Bia),('Whisky',W),('Nozes',W)):
    Image.fromarray(np.uint8(np.clip(sala0*(1-m)+src*m+.5,0,255))).save(f'previas/{c}_ambiente.jpg',quality=95,subsampling=0)
z=Image.new('RGB',(3200,1660),'white');D=ImageDraw.Draw(z);q=Image.new('RGB',(2800,2*760),'white')
from PIL import ImageFont
F=ImageFont.truetype('arialbd.ttf',30)
for k,c in enumerate(CS):
    a=Image.open(f'previas/{c}_ambiente.jpg');z.paste(a.resize((790,790),Image.LANCZOS),(k%4*800+5,k//4*830+38));D.text((k%4*800+10,k//4*830+3),c,fill='black',font=F)
    q.paste(a.crop((740,1040,1540,1780)).resize((700,648),Image.LANCZOS),(k%4*700,k//4*760))
Image.open('previas/Whisky_ambiente.jpg').save('previas/w.jpg')
z.save('previas/grade.jpg',quality=92);q.save('previas/zoom.jpg',quality=92)
