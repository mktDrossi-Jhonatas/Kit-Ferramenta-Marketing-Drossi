# tira os dois gomos herdados do capitone no topo do encosto (costas)
import numpy as np,cv2
from PIL import Image
from scipy.ndimage import median_filter,map_coordinates,gaussian_filter1d
from scipy.interpolate import PchipInterpolator
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/m50990/'
im=np.array(Image.open(open('saida_costas45.txt',encoding='utf-8').read().strip()).convert('RGB')).astype(np.float32);H,W=im.shape[:2]
tp=np.array([(1045,207),(1120,202.5),(1195,200.5),(1270,198.5),(1345,196.5),(1420,195),(1520,193),(1595,191),(1670,190),(1730,191)],float)
x0,x1=1120,1675;xs=np.arange(x0,x1);t=gaussian_filter1d(PchipInterpolator(tp[:,0],tp[:,1])(xs),12,mode='nearest')+1.5
prof=135;v=np.arange(3,prof,1.0)
Y=t[None,:]+v[:,None];X=np.tile(xs,(len(v),1)).astype(float)
f=np.stack([map_coordinates(im[...,k],[Y,X],order=3,mode='nearest') for k in range(3)],-1)
# base lisa: entre as colunas limpas das pontas e a mediana larga; mantem a variacao suave de cima p/ baixo
ext=np.pad(f,((0,0),(110,110),(0,0)),mode='reflect')
med=gaussian_filter1d(median_filter(ext,size=(1,181,1)),18,axis=1)[:,110:-110]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
tt=np.interp(xx,xs,t);vi=np.clip(yy-tt-v[0],0,len(v)-1);xi=np.clip(xx-x0,0,len(xs)-1)
novo=np.stack([map_coordinates(med[...,k],[vi,xi],order=1) for k in range(3)],-1)
g=im[470:610,1090:1680];g=g-cv2.GaussianBlur(g,(0,0),1.8);g=cv2.copyMakeBorder(g,0,H-140,0,W-590,cv2.BORDER_WRAP);g=np.roll(g,(180,1100),(0,1))
novo+=g*0.9
# quina de cima um pouco mais marcada, para o contorno nao se perder no fundo
novo*=(1-0.035*np.exp(-((yy-tt-2)/9.0)**2))[...,None]
fy=np.clip(tt-14,0,H-1);base=cv2.GaussianBlur(im,(0,0),1.0)
fundo=np.stack([map_coordinates(base[...,k],[fy+np.minimum(yy-tt,0)*0.2,xx],order=1) for k in range(3)],-1)
al=np.clip((yy-tt+1.5)/3,0,1)[...,None];alvo=fundo*(1-al)+novo*al
m=((yy>=tt-14)&(yy<=tt+prof-5)).astype(np.float32)
fade=np.clip((tt+prof-5-yy)/55,0,1)
m=cv2.GaussianBlur(m,(0,0),2)*np.where(yy>tt+20,fade,1)*np.clip((xx-x0)/55,0,1)*np.clip((x1-xx)/55,0,1)
out=np.clip(im*(1-m[...,None])+alvo*m[...,None],0,255)
o=Image.fromarray(np.round(out).astype(np.uint8));o.save(S+'costas_lisa.jpg',quality=95,subsampling=0)
a=Image.fromarray(im.astype(np.uint8));Z=Image.new('RGB',(1800,1020),(255,0,0))
for k,q in enumerate((a,o)):Z.paste(q.crop((820,150,1720,400)).resize((1800,500),Image.LANCZOS),(0,k*520))
Z.save(S+'zoom.jpg',quality=95)
