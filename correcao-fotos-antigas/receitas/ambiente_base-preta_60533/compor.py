# usa da IA so as duas bases (e a sombra junto delas); sala e estofado ficam os aprovados da 60504, nas 7 cores. Local.
import glob,numpy as np,cv2
from PIL import Image
D=glob.glob('W:/2026/Dmov/Corre*/Marisa/60504 *')[0]+'/_novas/'
ler=lambda p:np.array(Image.open(p).convert('RGB').resize((2048,2048),Image.LANCZOS),np.float32)
src=ler(D+'Grafite_ambiente_base-x_v1.jpg');ia=ler(glob.glob('ia/Grafite_*_v1.png')[0])
g=lambda i:cv2.cvtColor(i/255,cv2.COLOR_RGB2GRAY)
fora=np.full((2048,2048),255,np.uint8);fora[1400:1730,260:1840]=0
w=np.eye(2,3,dtype=np.float32);cc,w=cv2.findTransformECC(g(src),g(ia),w,cv2.MOTION_AFFINE,(3,100,1e-6),fora,5)
ia=cv2.warpAffine(ia,w,(2048,2048),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
print('ecc',round(cc,4),np.round(w,4).tolist())
ouro=np.array(Image.open('masc_ouro.png'))>127
lab=lambda i:cv2.cvtColor(i/255,cv2.COLOR_RGB2LAB)
novo=(lab(ia)[...,0]<28)&(cv2.dilate(ouro.astype(np.uint8),np.ones((15,15)))>0)
z=cv2.dilate((ouro|novo).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25))).astype(np.float32)
z=cv2.GaussianBlur(z,(0,0),4)
# estofado aprovado intacto: mascara = onde as 7 cores aprovadas diferem entre si
cores=['Bege','Azul-Marinho','Cinza','Grafite','Marrom','Marrom-Rato','Preto']
A={c:ler(D+f'{c}_ambiente_base-x_v1.jpg') for c in cores}
dif=np.max([np.abs(A[c]-A['Bege']).max(-1) for c in ['Preto','Azul-Marinho']],0)
m=cv2.morphologyEx((dif>14).astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
m=cv2.GaussianBlur(m.astype(np.float32),(0,0),.8)
Image.fromarray(np.uint8(m*255)).save('ia/masc_estofado.png')
z*=1-m
z[1425:1485,305:352]=0   # a IA criou um vulto atras da perna esquerda: fica o piso aprovado
p=((z>.02)&(z<.3)&(m<.01)&~ouro).astype(np.float32)
nb=lambda i:cv2.GaussianBlur(i*p[...,None],(0,0),20)/np.maximum(cv2.GaussianBlur(p,(0,0),20),1e-4)[...,None]
ia=ia+np.clip(np.where((cv2.GaussianBlur(p,(0,0),20)>1e-3)[...,None],nb(src)-nb(ia),0),-12,12)
for c in cores:
    o=A[c]*(1-z[...,None])+ia*z[...,None]
    Image.fromarray(np.uint8(o.clip(0,255)+.5)).save(f'ia/{c}_ambiente_base-preta_v1.jpg',quality=95,subsampling=0)
im=Image.new('RGB',(1580,1400),'white')
for k,c in enumerate(['Grafite','Bege']): im.paste(Image.open(f'ia/{c}_ambiente_base-preta_v1.jpg').crop((250,1050,1830,1750)),(0,k*700))
im.save('ia/zoom.jpg',quality=93)
