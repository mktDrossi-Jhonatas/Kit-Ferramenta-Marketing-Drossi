# usa da IA so a base (e a sombra junto dela); sala e estofado ficam os aprovados da 60464, nas 7 cores. Local.
import glob,numpy as np,cv2
from PIL import Image
D=glob.glob('W:/2026/Dmov/Corre*/Marisa/60464 *')[0]+'/_novas/'
ler=lambda p:np.array(Image.open(p).convert('RGB').resize((2048,2048),Image.LANCZOS),np.float32)
src=ler(D+'Grafite_ambiente_base-x_v1.jpg');ia=ler(glob.glob('ia/Grafite_*_v1.png')[0])
g=lambda i:cv2.cvtColor(i/255,cv2.COLOR_RGB2GRAY)
fora=np.full((2048,2048),255,np.uint8);fora[1100:1900,550:1450]=0
w=np.eye(2,3,dtype=np.float32);cc,w=cv2.findTransformECC(g(src),g(ia),w,cv2.MOTION_AFFINE,(3,100,1e-6),fora,5)
ia=cv2.warpAffine(ia,w,(2048,2048),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
print('ecc',round(cc,4),np.round(w,4).tolist())
ouro=np.array(Image.open('masc_ouro.png'))>127
lab=lambda i:cv2.cvtColor(i/255,cv2.COLOR_RGB2LAB)
novo=(lab(ia)[...,0]<28)&(cv2.dilate(ouro.astype(np.uint8),np.ones((15,15)))>0)
z=cv2.dilate((ouro|novo).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25))).astype(np.float32)
z=cv2.GaussianBlur(z,(0,0),4)
# estofado aprovado fica intacto: tudo que na foto de origem e tecido
m=np.array(Image.open('../ambiente_sala90003_60464/masc_90003_suave.png').convert('L').resize((2048,2048)),np.float32)/255
z*=1-m
# iguala a luz do tapete da IA com a da sala aprovada
p=((z>.02)&(z<.3)&(m<.01)&~ouro).astype(np.float32)
nb=lambda i:cv2.GaussianBlur(i*p[...,None],(0,0),20)/np.maximum(cv2.GaussianBlur(p,(0,0),20),1e-4)[...,None]
d=np.where((cv2.GaussianBlur(p,(0,0),20)>1e-3)[...,None],nb(src)-nb(ia),0)
ia=ia+np.clip(d,-12,12)
for c in ['Bege','Azul-Marinho','Cinza','Grafite','Marrom','Marrom-Rato','Preto']:
    a=ler(D+f'{c}_ambiente_base-x_v1.jpg')
    o=a*(1-z[...,None])+ia*z[...,None]
    Image.fromarray(np.uint8(o.clip(0,255)+.5)).save(f'ia/{c}_ambiente_base-preta_v1.jpg',quality=95,subsampling=0)
Image.open('ia/Grafite_ambiente_base-preta_v1.jpg').crop((500,1100,1500,1950)).resize((2000,1700),Image.LANCZOS).save('ia/zoom.jpg',quality=93)
