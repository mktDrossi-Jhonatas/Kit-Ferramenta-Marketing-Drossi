# Off White (sem amostra no banco): Bege aprovado, quase neutro e um pouco mais claro, so dentro da mascara
import cv2,numpy as np,glob,json
def ler(p,f=1): return cv2.imdecode(np.fromfile(p,np.uint8),f)
d=glob.glob('W:/2026/Corre*/_site/Marisa/112056 *')[0].replace(chr(92),'/')+'/'
F=json.load(open('fontes.json'))
M={'frente45':'m_frente45_suave.png','costas45':'../../data/mascaras/elisa-50___novas_Bege_costas45_aberto_runVaGEeZ_1_v1.png.png'}
for t,f in F.items():
    i=ler(d+f).astype(np.float32)/255; H,W=i.shape[:2]
    a=cv2.resize(ler(M[t],0),(W,H)).astype(np.float32)/255
    lab=cv2.cvtColor(i,cv2.COLOR_BGR2LAB); n=lab.copy(); k=a>0.9
    mb=float(np.median(lab[...,2][k])); L=lab[...,0]
    n[...,0]=L+ (100-L)*0.28*np.clip((L-20)/50,0,1)
    n[...,1]=lab[...,1]*0.2-0.2
    n[...,2]=(lab[...,2]-mb)*0.35+1.3
    r=cv2.cvtColor(n,cv2.COLOR_LAB2BGR)
    out=np.clip((i+a[...,None]*(r-i))*255+0.5,0,255).astype(np.uint8)
    p='_novas/Off-White_%s_local_v1.jpg'%t
    assert not glob.os.path.exists(d+p)
    cv2.imencode('.jpg',out,[1,95])[1].tofile(d+p)
    o=cv2.cvtColor(out.astype(np.float32)/255,cv2.COLOR_BGR2LAB)
    print(t,p,'Bege',[round(float(np.median(lab[...,c][k])),1) for c in range(3)],'OffWhite',[round(float(np.median(o[...,c][k])),1) for c in range(3)],'clip%',round(float((o[...,0][k]>97).mean()*100),2))
R=json.load(open('rec.json'))
for t in F: R['Off White|'+t]='_novas/Off-White_%s_local_v1.jpg'%t
json.dump(R,open('rec.json','w'),indent=1)
