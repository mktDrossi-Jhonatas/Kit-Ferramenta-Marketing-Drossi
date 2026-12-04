# tira o ferro preto da mascara local (L baixo); o contorno.py encosta na borda real
import json,glob,numpy as np,cv2
from PIL import Image
d=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/92020 *')[0]+'/'
E=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
for t,f in json.load(open('fontes.json')).items():
    rgb=np.array(Image.open(d+f).convert('RGB'));L=cv2.cvtColor(rgb.astype(np.float32)/255,cv2.COLOR_RGB2LAB)
    m=(np.array(Image.open(f'm_{t}_orig.png').convert('L').resize((rgb.shape[1],rgb.shape[0])))>127).astype(np.uint8)
    Lb=cv2.GaussianBlur(L,(0,0),0.7); ferro=((Lb[...,0]<32)&(np.hypot(Lb[...,1],Lb[...,2])<9)).astype(np.uint8)
    o=m.copy(); o[ferro>0]=0
    o=cv2.morphologyEx(o,cv2.MORPH_OPEN,E(3))
    n,lab,st,_=cv2.connectedComponentsWithStats(o)
    o=np.isin(lab,[i for i in range(1,n) if st[i,4]>3000]).astype(np.uint8)
    from scipy.ndimage import binary_fill_holes; o=binary_fill_holes(o).astype(np.uint8)
    Image.fromarray(o*255).save(f'm_{t}_seg.png');print(t,int(m.sum()),int(o.sum()))
