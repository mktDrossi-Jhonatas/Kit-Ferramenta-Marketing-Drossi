# guia: escurece o dourado da base no ambiente aprovado da 60464 (Grafite). Local.
import glob,numpy as np,cv2
from PIL import Image
D=glob.glob('W:/2026/Dmov/Corre*/Marisa/60464 *')[0]+'/_novas/'
a=np.array(Image.open(D+'Grafite_ambiente_base-x_v1.jpg').convert('RGB'),np.float32);H,W=a.shape[:2]
hsv=cv2.cvtColor(a/255,cv2.COLOR_RGB2HSV)
reg=np.zeros((H,W),np.uint8)
cv2.fillPoly(reg,[np.int32([(600,1465),(700,1465),(850,1560),(1000,1590),(1330,1505),(1390,1505),(1390,1790),(900,1865),(790,1865),(600,1720)])],1)
g=((hsv[...,1]>.33)&(hsv[...,0]>24)&(hsv[...,0]<52)&(reg>0)).astype(np.uint8)
g=cv2.morphologyEx(g,cv2.MORPH_OPEN,np.ones((3,3),np.uint8));g=cv2.morphologyEx(g,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
n,lb,st,_=cv2.connectedComponentsWithStats(g);k=np.zeros(n,bool);k[1:]=st[1:,4]>1500;g=k[lb].astype(np.uint8)
m=cv2.GaussianBlur(cv2.dilate(g,np.ones((3,3))).astype(np.float32),(0,0),.8)[...,None]
L=a@np.float32([.3,.59,.11]);preto=np.repeat(np.clip(8+L*.22,0,90)[...,None],3,2)
o=a*(1-m)+preto*m
Image.fromarray(np.uint8(o.clip(0,255))).save('guia_base_preta.png');Image.fromarray(g*255).save('masc_ouro.png')
Image.fromarray(np.uint8(o.clip(0,255))).crop((500,1100,1500,1950)).save('guia_zoom.png')
