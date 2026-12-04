# pes MM30 no castanho aprovado da 125066 (mesma base): leva a madeira (fora do estofado) para a mesma distribuicao Lab. uso: python madeira.py <entrada> <mascara> <saida>
import sys,glob,numpy as np,cv2
from PIL import Image
lab=lambda a:cv2.cvtColor(a.astype(np.float32)/255,cv2.COLOR_RGB2LAB)
def nucleo(L,fora):
    C=np.hypot(L[...,1],L[...,2]);h=np.degrees(np.arctan2(L[...,2],L[...,1]))
    k=(C>22)&(h>25)&(h<88)&(L[...,0]<80)&(L[...,0]>12)&fora
    n,lb,st,_=cv2.connectedComponentsWithStats(k.astype(np.uint8))
    return np.isin(lb,[j for j in range(1,n) if st[j,4]>st[1:,4].max()*0.03])
r=glob.glob('W:/2026/Dmov/Corre*Fotos/Elisa/125066 *')[0]+'/_novas/Bege_%s_baseMM30_v1.png'%('costas45' if 'costas' in sys.argv[1] else 'frente45')
R=lab(np.array(Image.open(r).convert('RGB')));yr=np.arange(R.shape[0])[:,None]>R.shape[0]*0.53
alvo=np.percentile(R[nucleo(R,yr&np.ones(R.shape[:2],bool))],[25,50,75],axis=0)
im=np.array(Image.open(sys.argv[1]).convert('RGB'));H,W=im.shape[:2];L=lab(im);C=np.hypot(L[...,1],L[...,2])
cob=np.array(Image.open(sys.argv[2]).convert('L')).astype(np.float32)/255
fora=(cob<0.5)&(np.arange(H)[:,None]>H*0.55)
nuc=nucleo(L,fora);org=np.percentile(L[nuc],[25,50,75],axis=0)
perto=cv2.dilate(nuc.astype(np.uint8),np.ones((21,21),np.uint8))>0
w=np.clip((C-6)/(20-6),0,1)*perto*(1-cob)
w=cv2.GaussianBlur(w.astype(np.float32),(0,0),0.8)*(1-cob)
N=L.copy();esc=np.clip((alvo[2,0]-alvo[0,0])/max(org[2,0]-org[0,0],1),0.85,1.1)
N[...,0]=np.clip((L[...,0]-org[1,0])*esc+alvo[1,0],0,100)
for c in (1,2):N[...,c]=L[...,c]*np.clip(alvo[1,c]/org[1,c],0.6,1.7)
novo=np.clip(cv2.cvtColor(N,cv2.COLOR_LAB2RGB)*255,0,255)
out=np.clip(im*(1-w[...,None])+novo*w[...,None],0,255).astype(np.uint8)
Image.fromarray(out).save(sys.argv[3],quality=95,subsampling=0)
print('madeira antes',org[1].round(1),'alvo',alvo[1].round(1),'depois',np.median(lab(out)[nuc],0).round(1))
