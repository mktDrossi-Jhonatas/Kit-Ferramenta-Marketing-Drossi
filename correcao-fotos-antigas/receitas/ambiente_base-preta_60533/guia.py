# guia: escurece o dourado SO das duas bases (a mesinha e a luminaria continuam douradas). Local.
import numpy as np,cv2
from PIL import Image
a=np.array(Image.open('origem.png').convert('RGB'),np.float32);H,W=a.shape[:2]
hsv=cv2.cvtColor(a/255,cv2.COLOR_RGB2HSV)
reg=np.zeros((H,W),np.uint8)
for x0,x1 in ((294,880),(1200,1810)): reg[1440:1710,x0:x1]=1
g=((hsv[...,1]>.36)&(hsv[...,0]>24)&(hsv[...,0]<52)&(reg>0)).astype(np.uint8)
g=cv2.morphologyEx(g,cv2.MORPH_OPEN,np.ones((3,3),np.uint8));g=cv2.morphologyEx(g,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
n,lb,st,_=cv2.connectedComponentsWithStats(g);k=np.zeros(n,bool);k[1:]=st[1:,4]>1500;g=k[lb].astype(np.uint8)
for p0,p1,t in (((1628,1601),(1768,1591),12),((295,1440),(297,1510),9)):
    e=np.zeros((H,W),np.uint8);cv2.line(e,p0,p1,1,t);g=g|(e&((hsv[...,1]>.22).astype(np.uint8)))
m=cv2.GaussianBlur(cv2.dilate(g,np.ones((3,3))).astype(np.float32),(0,0),.8)[...,None]
L=a@np.float32([.3,.59,.11]);preto=np.repeat(np.clip(8+L*.22,0,90)[...,None],3,2)
o=Image.fromarray(np.uint8((a*(1-m)+preto*m).clip(0,255)))
o.save('guia_base_preta.png');Image.fromarray(g*255).save('masc_ouro.png');o.crop((250,1050,1830,1750)).save('guia_zoom.png')
