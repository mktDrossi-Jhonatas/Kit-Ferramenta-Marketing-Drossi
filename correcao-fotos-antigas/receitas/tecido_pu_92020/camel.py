# Camel = Whisky aprovado + a diferenca Camel-Whisky das fotos do site (so tom/claridade, pixel a pixel; fundo intacto)
import glob,json,numpy as np,cv2
from PIL import Image
def d(p): return glob.glob('W:/2026/Corre*/_site/'+p)[0].replace(chr(92),'/')
A=d('Marisa/92020 *')+'/'; F=json.load(open('whisky/fontes.json'))
def lab(p): return cv2.cvtColor(np.array(Image.open(p).convert('RGB'),np.float32)/255,cv2.COLOR_RGB2LAB)
def site(c):
    l=lab(A+c+'/foto_02.jpg').reshape(-1,3); return np.median(l[(np.hypot(l[:,1],l[:,2])>18)&(l[:,0]>25)],0)
dif=np.array([8.1,-3.1,3.4])  # diferenca Camel-Whisky medida na 92034 (o site desta ref mostra Nozes no lugar)
R={}
for t,f in F.items():
    orig=np.array(Image.open(A+f).convert('RGB'),np.float32); l=lab(A+f)
    al=np.array(Image.open(f'whisky/m_{t}_suave.png').convert('L'),np.float32)/255
    m=cv2.erode((al>0.8).astype(np.uint8),np.ones((5,5)))>0; med=np.median(l[m],0)
    n=l.copy(); w=np.clip(l[...,0]/med[0],0,1.15)
    n[...,0]=np.clip(l[...,0]+dif[0]*w,0,100); c=np.clip(np.hypot(l[...,1],l[...,2])/np.hypot(med[1],med[2]),0,1.15)
    n[...,1]+=dif[1]*c; n[...,2]+=dif[2]*c
    rgb=(np.clip(cv2.cvtColor(n,cv2.COLOR_LAB2RGB),0,1)*255).astype(np.float32)
    ext=lambda x:cv2.GaussianBlur(x*m[...,None],(0,0),2.0)/np.maximum(cv2.GaussianBlur(m.astype(np.float32),(0,0),2.0),1e-3)[...,None]
    fx=(~m)[...,None]; vel=np.where(fx,ext(orig),orig); nov=np.where(fx,ext(rgb),rgb)
    out=np.clip(orig+al[...,None]*(nov-vel)+0.5,0,255).astype(np.uint8)
    nome=f'Camel_{t}_whisky_v2.jpg'; Image.fromarray(out).save('prev_'+nome,quality=95); R['Camel|'+t]=nome
    print(t,'whisky',np.round(med,1),'camel',np.round(np.median(lab('prev_'+nome)[m],0),1))
json.dump(R,open('camel.json','w'),indent=1)
