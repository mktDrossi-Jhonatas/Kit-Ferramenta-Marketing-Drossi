# completa a fresta sombreada entre encosto e braço e o canto atrás do pé
import json,glob,numpy as np,cv2
from PIL import Image
d=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/96222 *')[0]+'/';f=json.load(open('fontes.json'))['frente45'];E=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
L=cv2.cvtColor(np.array(Image.open(d+f).convert('RGB')).astype(np.float32)/255,cv2.COLOR_RGB2LAB)
o=(np.array(Image.open('m_frente45_seg2.png'))>127).astype(np.uint8);b=cv2.GaussianBlur(L[...,2],(0,0),0.8)
for (x0,y0,x1,y1),bm,lm in [((770,560,990,830),1.2,3),((1520,1280,1660,1470),4.0,14)]:
    z=np.zeros_like(o);z[y0:y1,x0:x1]=1
    add=(z&((b>bm)&(L[...,0]>lm)).astype(np.uint8))
    add=cv2.morphologyEx(add,cv2.MORPH_OPEN,E(3))
    u=cv2.morphologyEx(o|add,cv2.MORPH_CLOSE,E(9))&(L[...,0]>lm).astype(np.uint8)
    o=np.where(z>0,u|o,o).astype(np.uint8)
    print(int(add.sum()))
Image.fromarray(o*255).save('m_frente45_seg2.png')
