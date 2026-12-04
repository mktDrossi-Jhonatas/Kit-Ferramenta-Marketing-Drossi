# troca a base da frente 45 pela base do anuncio avulso (colagem local, sem creditos)
import numpy as np,cv2,glob,sys
from PIL import Image
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/base_mm30/'
d=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/50990 *')[0]+'/'
a=np.array(Image.open(d+'_novas/Bege_frente45_2k_7zATcs_banco_v1.jpg').convert('RGB')).astype(np.float32);H,W=a.shape[:2]
cob=np.array(Image.open('../recolor_estudio_giratoria-mm30_50990/m_frente45_suave.png').convert('L')).astype(np.float32)/255
lab=cv2.cvtColor(a/255,cv2.COLOR_RGB2LAB);C=np.hypot(lab[...,1],lab[...,2])
# 1) apaga a base antiga (madeira e sapatas), mantendo a sombra do chao
zona=np.zeros((H,W),np.uint8);cv2.fillPoly(zona,[np.array([(470,1280),(1620,1280),(1620,1700),(1310,1960),(1180,1960),(470,1790)],np.int32)],1)
velha=(((C>14)&(lab[...,0]<90))|(lab[...,0]<45)).astype(np.uint8)*zona*(cob<0.5)
velha=cv2.morphologyEx(velha.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
velha=cv2.dilate(velha,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17)))
SOBE,DESCE=int(sys.argv[2]),int(sys.argv[3])
velha=np.maximum(velha,cv2.dilate((cob>0.02).astype(np.uint8),np.ones((11,11),np.uint8)))
val=(velha==0).astype(np.float32)
val=cv2.erode(val,np.ones((5,5),np.uint8))
fundo=np.zeros_like(a);peso=np.zeros((H,W),np.float32)
for s in (9,25,70,180,420):
    num=cv2.GaussianBlur(a*val[...,None],(0,0),s);den=cv2.GaussianBlur(val,(0,0),s)
    f=num/np.maximum(den,1e-5)[...,None];w=np.clip(den/0.25,0,1)*(1-peso)
    fundo+=f*w[...,None];peso+=w
fundo/=np.maximum(peso,1e-5)[...,None]
ruido=cv2.GaussianBlur(np.random.default_rng(1).normal(0,1,(H,W)).astype(np.float32),(0,0),0.7)
fundo+=ruido[...,None]*0.8
m=cv2.GaussianBlur(velha.astype(np.float32),(0,0),2.5)
limpo=a*(1-m[...,None])+fundo*m[...,None]
limpo=cv2.warpAffine(limpo.astype(np.float32),np.float32([[1,0,0],[0,1,DESCE]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
# 2) base nova: afim ajustada pelos 4 pes (esquerdo, frente, direito, tras)
b=np.array(Image.open('base_rgba.png')).astype(np.float32)
src=np.array([(125,716),(640,926),(842,648),(436,546)],float);dst=np.array([(548,1748),(1243,1915),(1540,1636),(958,1496)],float)
dst[:,1]+=DESCE
X=np.c_[src,np.ones(4)];M=np.linalg.lstsq(X,dst,rcond=None)[0].T
print('afim',M.round(3).tolist(),'erro',np.abs(X@M.T-dst).max(1).round())
pm=b.copy();pm[...,:3]*=pm[...,3:]/255
nb=cv2.warpAffine(pm,M,(W,H),flags=cv2.INTER_CUBIC,borderValue=0)
al=np.clip(nb[...,3]/255,0,1);cor=nb[...,:3]/np.maximum(al,1e-3)[...,None]
dentro=cv2.erode((al>0.97).astype(np.uint8),np.ones((5,5),np.uint8))[...,None]
cor=np.clip(cor+0.45*(cor-cv2.GaussianBlur(cor.astype(np.float32),(0,0),1.2))*dentro,0,255)
sobe=np.float32([[1,0,0],[0,1,-SOBE]])
cob=cv2.warpAffine(cob,sobe,(W,H));a=cv2.warpAffine(a,sobe,(W,H),borderMode=cv2.BORDER_REPLICATE)
# 3) sombra do assento sobre a madeira: mais escuro logo abaixo do estofado
tec=(cob>0.5).astype(np.float32)
acima=np.zeros_like(tec)
for dy in range(8,150,8): acima=np.maximum(acima,np.roll(tec,dy,0)*(1-dy/150))
sombra=1-0.55*cv2.GaussianBlur(acima,(0,0),10)
cor=cor*sombra[...,None]
res=limpo*(1-al[...,None])+cor*al[...,None]
res=res*(1-cob[...,None])+a*cob[...,None]
Image.fromarray(np.clip(np.round(res),0,255).astype(np.uint8)).save(S+sys.argv[1],quality=95,subsampling=0)
