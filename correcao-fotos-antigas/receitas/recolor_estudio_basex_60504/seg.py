# mascara local do app veio limpa, 2-4 px para dentro: abre 4 px e tira a madeira (b alto); o contorno.py encosta na borda real
import json,glob,numpy as np,cv2
from PIL import Image
d=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/60464 *')[0]+'/'
E=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
for t,f in json.load(open('fontes.json')).items():
    rgb=np.array(Image.open(d+f).convert('RGB'));L=cv2.cvtColor(rgb.astype(np.float32)/255,cv2.COLOR_RGB2LAB)
    m=(np.array(Image.open(f'm_{t}_orig.png').convert('L').resize((rgb.shape[1],rgb.shape[0])))>127).astype(np.uint8)
    Ls=cv2.GaussianBlur(L,(0,0),1.0)
    madeira=((Ls[...,2]>22)|(Ls[...,0]<30)).astype(np.uint8)
    o=cv2.dilate(m,E(9)); o[(madeira>0)&(m==0)]=0
    o[(cv2.erode(madeira,E(3))>0)]=0
    fundo=(Ls[...,0]>93.5)&(np.hypot(Ls[...,1],Ls[...,2])<3.5); o[fundo&(m==0)]=0
    o=cv2.morphologyEx(o,cv2.MORPH_OPEN,E(3))
    n,lab,st,_=cv2.connectedComponentsWithStats(o)
    o=np.isin(lab,[i for i in range(1,n) if st[i,4]>3000]).astype(np.uint8)
    Image.fromarray(o*255).save(f'm_{t}_seg.png');print(int(m.sum()),int(o.sum()))
