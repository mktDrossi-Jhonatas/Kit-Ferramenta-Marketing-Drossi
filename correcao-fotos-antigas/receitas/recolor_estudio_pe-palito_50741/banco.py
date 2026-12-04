# Bege no tom do banco (Suede, base PRETO): frente L81, costas L71; a,b do banco. uso: python banco.py frente45 81
import json,glob,sys,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
d=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/50741 *')[0]+'/';F=json.load(open('fontes.json'))
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/m50741/'
t,L_alvo=sys.argv[1],float(sys.argv[2])
cob=np.array(Image.open(f'm_{t}_suave.png')).astype(np.float32)/255
nuc=cv2.erode((cob>0.99).astype(np.uint8),np.ones((5,5),np.uint8))
rgb=np.array(Image.open(d+F[t]).convert('RGB'));enc=cv2.inpaint(rgb,(1-nuc).astype(np.uint8),5,cv2.INPAINT_TELEA).astype(np.float32)/255
L=cv2.cvtColor(enc,cv2.COLOR_RGB2LAB);med=np.median(cv2.cvtColor(rgb.astype(np.float32)/255,cv2.COLOR_RGB2LAB)[nuc>0],0)
alvo=np.array([L_alvo,0.5,10.2]);gm=np.log(alvo[0]/100)/np.log(med[0]/100)
L0=L[...,0].copy();L[...,0]=100*np.clip(L[...,0]/100,0,1)**gm
# a,b: tira a tendência de tom por claridade da foto (sombra amarelada) e aplica a curva da 96222 aprovada
src=cv2.cvtColor(rgb.astype(np.float32)/255,cv2.COLOR_RGB2LAB)[nuc>0]
qs=np.percentile(src[:,0],np.linspace(0,100,25));xc=[];tr=[]
for p,q in zip(qs[:-1],qs[1:]):
    k=src[(src[:,0]>=p)&(src[:,0]<=q)];xc.append(np.median(k[:,0]));tr.append(np.median(k[:,1:],0))
tr=np.array(tr)
for c,(xs,ys) in enumerate([([40,63,74,81,90,100],[2.2,1.9,1.4,0.6,0.3,0.2]),([40,63,74,81,87,92,100],[11.5,11.3,10.8,10.2,9.0,6.5,3.0])]):
    L[...,c+1]+=np.interp(L[...,0],xs,ys)-np.interp(L0,xc,tr[:,c])
novo=np.clip(cv2.cvtColor(L,cv2.COLOR_LAB2RGB),0,1);fin=np.clip(rgb/255.0+cob[...,None]*(novo-enc),0,1)
sai=S+f'Bege_{t}_banco.jpg';Image.fromarray(np.round(fin*255).astype(np.uint8)).save(sai,quality=95,subsampling=0)
fm=np.median(cv2.cvtColor(fin.astype(np.float32),cv2.COLOR_RGB2LAB)[nuc>0],0)
print('antes',med.round(1),'depois',fm.round(1),'dE antes',round(float(np.linalg.norm(med-alvo)),1))
