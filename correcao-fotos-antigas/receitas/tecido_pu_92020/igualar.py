# costas Whisky saiu mais clara/amarela: leva o tom ao da frente (so o estofado, fundo intacto). Arquivo novo.
import glob,json,os,numpy as np,cv2
from PIL import Image
A=glob.glob('W:/2026/Corre*/_site/Marisa/92020 *')[0].replace(chr(92),'/')+'/'
F=json.load(open('whisky/fontes.json'))
lab=lambda x:cv2.cvtColor((x/255).astype(np.float32),cv2.COLOR_RGB2LAB)
def ler(t):
    o=np.array(Image.open(A+F[t]).convert('RGB'),np.float32); al=np.array(Image.open(f'whisky/m_{t}_suave.png').convert('L'),np.float32)/255
    m=cv2.erode((al>0.8).astype(np.uint8),np.ones((5,5)))>0; return o,al,m
f,_,mf=ler('frente45'); c,al,m=ler('costas45'); lf=lab(f); l=lab(c); a=np.median(lf[mf],0); b=np.median(l[m],0)
n=l.copy(); n[...,0]=l[...,0]+(a[0]+0.8-b[0])*np.clip(l[...,0]/b[0],0,1.1)
w=np.clip(np.hypot(l[...,1],l[...,2])/np.hypot(b[1],b[2]),0,1.15); n[...,1]+=(a[1]-b[1])*w; n[...,2]+=(a[2]-b[2])*w
rgb=np.clip(cv2.cvtColor(n.astype(np.float32),cv2.COLOR_LAB2RGB),0,1).astype(np.float32)*255
ext=lambda x:cv2.GaussianBlur(x*m[...,None],(0,0),2.0)/np.maximum(cv2.GaussianBlur(m.astype(np.float32),(0,0),2.0),1e-3)[...,None]
fx=(~m)[...,None]; out=np.clip(c+al[...,None]*(np.where(fx,ext(rgb),rgb)-np.where(fx,ext(c),c))+0.5,0,255).astype(np.uint8)
rel='_novas/Whisky_costas45_igualada_v1.png'; assert not os.path.exists(A+rel); Image.fromarray(out).save(A+rel)
F['costas45']=rel; json.dump(F,open('whisky/fontes.json','w'))
print('frente',a.round(1),'costas antes',b.round(1),'depois',np.median(lab(out.astype(np.float32))[m],0).round(1))
