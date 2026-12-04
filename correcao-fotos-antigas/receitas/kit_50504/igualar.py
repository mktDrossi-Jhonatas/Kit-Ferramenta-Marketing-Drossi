# kit Bege 50504: iguala o tom das 2 poltronas ao da namoradeira (so o estofado). uso: python igualar.py [forca]
import cv2,numpy as np,glob,sys
def ler(p,f=1): return cv2.imdecode(np.fromfile(p,np.uint8),f)
d=glob.glob('W:/2026/Corre*/_site/Marisa/50504*')[0].replace(chr(92),'/')
k=ler(d+'/_novas/Bege_kitmisto_misto-3_ktmwzb_v1.jpg'); H,W=k.shape[:2]
F=float(sys.argv[1]) if len(sys.argv)>1 else 1.0
boxes={'polt1':(0,0,.5,.47),'polt2':(.5,0,1,.47),'sofa':(.2,.47,.8,.93)}
lab=cv2.cvtColor(k.astype(np.float32)/255,cv2.COLOR_BGR2LAB)
M={}
for n,(x0,y0,x1,y1) in boxes.items():
    m=ler(n+'.mask.png',0).astype(np.float32)/255
    f=np.zeros((H,W),np.float32); f[int(y0*H):int(y0*H)+m.shape[0],int(x0*W):int(x0*W)+m.shape[1]]=m; M[n]=f
def px(n): return lab[cv2.erode((M[n]>.5).astype(np.uint8),np.ones((5,5),np.uint8))>0]
# comprime so as luzes (assento/encosto estourados), preservando a textura fina; aquece junto
xs=[0,70,80,86,91,95,98.5,100]; ys=[0,70,79.3,83.8,87,89.3,91.6,93]
L=lab[...,0]; out=lab.copy()
for n in ('polt1','polt2'):
    mm=((M[n]>0.02)&(L>35)).astype(np.float32)
    base=cv2.GaussianBlur(L*mm,(0,0),3)/np.maximum(cv2.GaussianBlur(mm,(0,0),3),1e-4)
    base=np.where(mm>0,base,L)
    Ln=np.interp(base,xs,ys)+(L-base)*1.15
    alta=np.clip((base-80)/15,0,1)
    novo=np.dstack([L+F*(Ln-L),lab[...,1]+F*1.9*alta,lab[...,2]+F*2.7*alta]).astype(np.float32)
    # nao toca na base preta que a mascara pega por baixo do assento
    w=(cv2.GaussianBlur(M[n],(0,0),0.6)*np.clip((L-40)/25,0,1))[...,None]
    out=out*(1-w)+novo*w
res=(np.clip(cv2.cvtColor(out.astype(np.float32),cv2.COLOR_LAB2BGR),0,1)*255+.5).astype(np.uint8)
tudo=np.maximum(M['polt1'],M['polt2'])
fora=cv2.dilate((tudo>0).astype(np.uint8),np.ones((9,9),np.uint8))==0
res[fora]=k[fora]
cv2.imencode('.jpg',res,[1,95])[1].tofile('Bege_kit_igualado.jpg')
lab=cv2.cvtColor(res.astype(np.float32)/255,cv2.COLOR_BGR2LAB)
for n in boxes: print(n,'estofado p50/p90/p99',np.round(np.percentile(px(n)[:,0],[50,90,99]),1))
for n,(x,y) in {'polt E':(.23,.25),'polt D':(.71,.25),'sofa':(.40,.69)}.items():
    print(n,'assento',np.round(np.median(lab[int(y*H)-12:int(y*H)+12,int(x*W)-25:int(x*W)+25].reshape(-1,3),0),1))
def q(i,t):
    i=cv2.resize(i,(800,800),interpolation=cv2.INTER_AREA); f=np.full((840,800,3),255,np.uint8); f[40:]=i; cv2.putText(f,t,(10,28),0,.8,(0,0,0),2,cv2.LINE_AA); return f
cv2.imwrite('comparar_bege.jpg',np.hstack([q(k,'Atual'),np.full((840,10,3),60,np.uint8),q(res,'Poltronas igualadas')]),[1,93])
z=lambda i:cv2.resize(i[int(H*.04):int(H*.47),0:int(W*.5)],None,fx=1.8,fy=1.8)
cv2.imwrite('zoom_bege.jpg',np.hstack([z(k),z(res)]),[1,93])
m=np.hstack([ler(n+'.prev.jpg') for n in boxes if ler(n+'.prev.jpg').shape==ler('polt1.prev.jpg').shape]); cv2.imwrite('mascaras.jpg',m)
