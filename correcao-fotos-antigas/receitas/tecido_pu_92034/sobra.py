# procura sobra da cor de origem (laranja/bege) em volta do estofado nas fotos recoloridas
import glob,json,numpy as np,cv2
from PIL import Image
def d(p): return glob.glob('W:/2026/Corre*/_site/'+p)[0].replace(chr(92),'/')
A=d('Marisa/92034 *')+'/'
def lab(p): return cv2.cvtColor(np.array(Image.open(p).convert('RGB'),np.float32)/255,cv2.COLOR_RGB2LAB)
W=json.load(open('whisky/fontes.json'));R=json.load(open('whisky/rec.json'))
for c in ['Preto','Verde']:
    for t in W:
        l=lab(A+R[c+'|'+t]); s=((l[...,2]>8)&(l[...,1]>3)).astype(np.uint8)
        n,_,st,_=cv2.connectedComponentsWithStats(s)
        print(c,t,[tuple(int(v) for v in st[i]) for i in range(1,n) if st[i,4]>25])
