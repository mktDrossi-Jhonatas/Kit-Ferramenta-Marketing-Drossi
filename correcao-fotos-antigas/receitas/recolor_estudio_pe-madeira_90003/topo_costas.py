# tira os sulcos herdados do capitone no topo do encosto: desenrola a faixa pela borda real, interpola os sulcos e reenrola numa curva lisa
import numpy as np,cv2
from PIL import Image
from scipy.ndimage import map_coordinates,gaussian_filter1d
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/m90003/'
im=np.array(Image.open(open('saida_costas45.txt',encoding='utf-8').read().strip()).convert('RGB')).astype(np.float32);H,W=im.shape[:2]
m=np.array(Image.open('m_costas45_suave.png').convert('L'))
x0,x1=1100,1700;xs=np.arange(x0,x1)
tr=np.array([np.argmax(m[150:300,x]>127)+150 for x in xs],float);tr=gaussian_filter1d(tr,2.5,mode='nearest')
janelas=[(1195,1370),(1460,1625)]
limpo=np.ones(len(xs),bool)
for a,b in janelas: limpo[(xs>=a)&(xs<b)]=False
ts=np.polyval(np.polyfit(xs[limpo],tr[limpo],3),xs)
e=np.clip(np.minimum(xs-x0,x1-1-xs)/40,0,1);ts=tr+(ts-tr)*e
v=np.arange(-20,181,1.0);Y=tr[None,:]+v[:,None];X=np.tile(xs,(len(v),1)).astype(float)
F=np.stack([map_coordinates(im[...,k],[Y,X],order=3,mode='nearest') for k in range(3)],-1).astype(np.float32)
baixa=cv2.GaussianBlur(F,(0,0),2.2);alta=F-baixa;nova=baixa.copy()
for a,b in janelas:
    i,j=a-x0,b-x0
    esq=baixa[:,i-14:i+2].mean(1);dire=baixa[:,j-2:j+14].mean(1)
    u=np.linspace(0,1,j-i)[None,:,None];nova[:,i:j]=esq[:,None,:]*(1-u)+dire[:,None,:]*u
    # grao: tomado de uma faixa limpa mais abaixo, na mesma coluna
    g=im[520:520+len(v),a:b].astype(np.float32);g=g-cv2.GaussianBlur(g,(0,0),2.2)
    peso=np.clip((v+2)/8,0,1)[:,None,None]
    alta[:,i:j]=alta[:,i:j]*(1-peso)+g*peso
G=nova+alta
r=np.zeros(len(xs))
for a,b in janelas: r=np.maximum(r,np.clip(np.minimum(xs-(a-14),(b+14)-xs)/22,0,1))
q=np.clip((165-v)/80,0,1)[:,None]*r[None,:]
G=F*(1-q[...,None])+G*q[...,None]
yy=np.arange(H)[:,None]-ts[None,:]
vi=np.clip(yy-v[0],0,len(v)-1);xi=np.tile(np.arange(len(xs)),(H,1)).astype(float)
volta=np.stack([map_coordinates(G[...,k],[vi,xi],order=3,mode='nearest') for k in range(3)],-1)
al=(np.clip((yy-v[0])/6,0,1)*np.clip((v[-1]-yy)/25,0,1))[...,None]
out=im.copy();out[:,x0:x1]=np.clip(im[:,x0:x1]*(1-al)+volta*al,0,255)
o=Image.fromarray(np.round(out).astype(np.uint8));o.save(S+'costas_lisa.jpg',quality=95,subsampling=0)
a=Image.fromarray(im.astype(np.uint8));Z=Image.new('RGB',(1800,1100),(255,0,0))
for k,p in enumerate((a,o)):Z.paste(p.crop((860,150,1860,450)).resize((1800,540),Image.LANCZOS),(0,k*560))
Z.save(S+'zoom.jpg',quality=95)
