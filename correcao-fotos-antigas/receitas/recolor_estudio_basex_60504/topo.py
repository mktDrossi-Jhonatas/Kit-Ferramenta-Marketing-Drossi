# a mascara ficava ~8 px abaixo da borda iluminada do alto: cresce para cima pelo tom creme (fundo e neutro)
import json,glob,numpy as np,cv2
from PIL import Image
d=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/60464 *')[0]+'/'
E=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
for t,f in json.load(open('fontes.json')).items():
    rgb=np.array(Image.open(d+f).convert('RGB'));L=cv2.cvtColor(rgb.astype(np.float32)/255,cv2.COLOR_RGB2LAB)
    m=(np.array(Image.open(f'm_{t}_suave.png'))>127).astype(np.uint8)
    S=rgb.shape[0]/m.shape[0]; m=cv2.resize(m,(rgb.shape[1],rgb.shape[0]),interpolation=cv2.INTER_NEAREST)
    b=cv2.GaussianBlur(L[...,2],(0,0),1.2); a=cv2.GaussianBlur(L,(0,0),1.2)
    fundo=cv2.GaussianBlur(L[...,2]*(cv2.dilate(m,E(61))==0),(0,0),40)/np.maximum(cv2.GaussianBlur((cv2.dilate(m,E(61))==0).astype(np.float32),(0,0),40),1e-3)
    cor=(((b-fundo)>0.9)&(b<18)).astype(np.uint8); cor[int(rgb.shape[0]*0.5):]=0
    o=m.copy(); k=np.array([[0,1,0],[1,1,1],[0,0,0]],np.uint8)   # cresce so para cima e para os lados
    for _ in range(int(14*rgb.shape[0]/2048)): o|=cv2.dilate(o,k,anchor=(1,0))&cor
    for _ in range(int(14*rgb.shape[0]/2048)): o|=cv2.dilate(o,E(3))&cor
    o=cv2.morphologyEx(o,cv2.MORPH_CLOSE,E(5))
    print(t,rgb.shape,int(o.sum())-int(m.sum()))
    Image.fromarray(o*255).resize((int(o.shape[1]/S),int(o.shape[0]/S)),Image.LANCZOS).save(f'm_{t}_seg.png')
