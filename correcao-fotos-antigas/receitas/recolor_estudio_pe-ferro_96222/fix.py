import json,glob,numpy as np,cv2
from PIL import Image
d=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/96222 *')[0]+'/'
F=json.load(open('fontes.json'));E=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
for t,f in F.items():
    rgb=np.array(Image.open(d+f).convert('RGB'));L=cv2.cvtColor(rgb.astype(np.float32)/255,cv2.COLOR_RGB2LAB)
    o=(np.array(Image.open(f'm_{t}_seg.png'))>127).astype(np.uint8)
    b=cv2.GaussianBlur(L[...,2],(0,0),0.8)
    # cresce pela cor do tecido (pega faixas de borda perdidas)
    cor=((b>4.5)&(L[...,0]>25)).astype(np.uint8)
    for _ in range(5): o|=cv2.dilate(o,E(3))&cor
    if t=='frente45':   # lateral atrás do pé traseiro direito
        z=np.zeros_like(o);z[960:1230,1700:1900]=1
        k=cv2.morphologyEx(cor&z,cv2.MORPH_OPEN,E(3));n,lab,st,_=cv2.connectedComponentsWithStats(k)
        o|=np.isin(lab,[i for i in range(1,n) if st[i,4]>600]).astype(np.uint8)
    # frestas escuras entre encosto e braço: dentro do móvel, com tom do tecido
    fech=cv2.morphologyEx(o,cv2.MORPH_CLOSE,E(31))
    fresta=fech&(~o&1)&((L[...,0]>6)&(b>2.5)).astype(np.uint8)
    o|=cv2.morphologyEx(fresta,cv2.MORPH_OPEN,E(3))
    Image.fromarray(o*255).save(f'm_{t}_seg2.png')
