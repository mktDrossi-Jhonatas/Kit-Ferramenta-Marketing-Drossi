# frente atual da 50990: so troca o tom da madeira (estofado intacto). Gera opcoes mel (foto do anuncio) e castanho escuro + folha
import cv2, numpy as np, glob
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/base_mm30/'
def ler(p,f=cv2.IMREAD_COLOR): return cv2.imdecode(np.fromfile(p,np.uint8),f)
lab=lambda a:cv2.cvtColor(a.astype(np.float32)/255,cv2.COLOR_BGR2LAB)
def nucleo(L,fora):
    C=np.hypot(L[...,1],L[...,2]);h=np.degrees(np.arctan2(L[...,2],L[...,1]))
    k=(C>22)&(h>25)&(h<88)&(L[...,0]<80)&(L[...,0]>12)&fora
    n,lb,st,_=cv2.connectedComponentsWithStats(k.astype(np.uint8))
    return np.isin(lb,[j for j in range(1,n) if st[j,4]>st[1:,4].max()*0.03])
d=glob.glob('W:/2026/Corre*/_site/*/50990 *')[0].replace(chr(92),'/')
im=ler(d+'/_novas/Bege_frente45_2k_7zATcs_banco_v1.jpg'); H,W=im.shape[:2]; L=lab(im); C=np.hypot(L[...,1],L[...,2])
cob=ler('../recolor_estudio_giratoria-mm30_50990/m_frente45_suave.png',0).astype(np.float32)/255
nuc=nucleo(L,(cob<0.5)&(np.arange(H)[:,None]>H*0.55)); org=np.percentile(L[nuc],[25,50,75],axis=0)
perto=cv2.dilate(nuc.astype(np.uint8),np.ones((21,21),np.uint8))>0
w=np.clip((C-6)/14,0,1)*perto*(1-cob); w=cv2.GaussianBlur(w.astype(np.float32),(0,0),0.8)*(1-cob)
b=ler('base_rgba.png',cv2.IMREAD_UNCHANGED); Lb=lab(b[...,:3]); mel=np.percentile(Lb[nucleo(Lb,b[...,3]>250)],[25,50,75],axis=0)
escuro=org.copy(); escuro[:,0]*=0.68; escuro[:,1]*=0.72; escuro[:,2]*=0.62
saidas=[('Atual',im)]
for nome,alvo in (('Mel (como o anuncio)',mel),('Castanho escuro',escuro)):
    N=L.copy(); esc=np.clip((alvo[2,0]-alvo[0,0])/max(org[2,0]-org[0,0],1),0.75,1.15)
    N[...,0]=np.clip((L[...,0]-org[1,0])*esc+alvo[1,0],0,100)
    for c in (1,2): N[...,c]=L[...,c]*np.clip(alvo[1,c]/org[1,c],0.5,1.7)
    novo=np.clip(cv2.cvtColor(N,cv2.COLOR_LAB2BGR)*255,0,255)
    out=np.clip(im*(1-w[...,None])+novo*w[...,None],0,255).astype(np.uint8)
    cv2.imwrite(S+'50990_frente_atual_%s.jpg'%nome.split()[0].lower(),out,[1,95]); saidas.append((nome,out))
    print(nome,'madeira',np.median(lab(out)[nuc],0).round(1))
    print('  estofado alterado (px):',int((np.abs(out.astype(int)-im).max(2)[cob>0.99]>2).sum()))
print('madeira atual',org[1].round(1),'anuncio',mel[1].round(1))
def q(img,t):
    img=cv2.resize(img,(800,800),interpolation=cv2.INTER_AREA); f=np.full((850,800,3),255,np.uint8); f[50:]=img
    cv2.putText(f,t,(14,35),0,0.9,(0,0,0),2,cv2.LINE_AA); return f
sep=np.full((850,10,3),60,np.uint8)
cv2.imwrite(S+'50990_frente_atual_cores.jpg',np.hstack([q(saidas[0][1],saidas[0][0]),sep,q(saidas[1][1],saidas[1][0]),sep,q(saidas[2][1],saidas[2][0])]),[1,93])
