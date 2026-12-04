# suaviza a sombra arredondada na lateral do braço: corrige só a luz de baixa frequência (a textura fica)
import numpy as np,cv2
from PIL import Image
p=open('sala_mestre.txt',encoding='utf-8').read().replace('_v4.png','_v3.png');a=np.array(Image.open(p).convert('RGB')).astype(np.float32)/255
x0,y0=1270,1340;W,H=220,200;S=5
c=a[y0:y0+H,x0:x0+W].copy();L=cv2.cvtColor(c,cv2.COLOR_RGB2LAB)
# tecido = lateral (sem pés, mesa, chão)
fab=np.zeros((H,W),np.uint8)
cv2.fillPoly(fab,[np.array([(150,0),(930,0),(930,200),(1080,260),(1080,690),(990,710),(560,885),(390,960),(130,990),(130,300)])//S],1)
pp=np.zeros((H,W),np.uint8)
for q_ in ([(298,590),(315,562),(350,555),(390,570),(398,590),(385,1000),(260,1000),(285,750)],[(1005,340),(1035,318),(1088,330),(1092,360),(1070,720),(1099,999),(990,999),(965,785),(890,762),(895,748),(975,715),(995,640)]):
    cv2.fillPoly(pp,[np.array(q_)//S],1)
leg=(cv2.dilate(pp,np.ones((3,3),np.uint8))&(L[...,0]<45).astype(np.uint8))|cv2.erode(pp,np.ones((3,3),np.uint8))
fab&=1-leg
reg=np.zeros((H,W),np.uint8)
cv2.fillPoly(reg,[np.array([(190,640),(300,470),(390,350),(520,270),(660,300),(740,430),(740,620),(660,800),(560,885),(420,945),(220,975),(170,800)])//S],1)
w=fab.astype(np.float32);low=cv2.GaussianBlur(L[...,0]*w,(0,0),5)/np.maximum(cv2.GaussianBlur(w,(0,0),5),1e-3)
# luz esperada: plano suave ajustado ao tecido ao redor da sombra
anel=(cv2.dilate(reg,np.ones((25,25),np.uint8))&(1-cv2.dilate(reg,np.ones((3,3),np.uint8)))&fab)>0
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
A=np.stack([np.ones_like(xx),xx,yy,xx*yy,xx**2,yy**2],-1)
co=np.linalg.lstsq(A[anel],low[anel],rcond=None)[0];alvo=A@co
delta=np.clip(alvo-low,-4,22)
m=cv2.GaussianBlur((reg&fab).astype(np.float32),(0,0),4)*cv2.GaussianBlur(fab.astype(np.float32),(0,0),0.8)*fab
delta=cv2.GaussianBlur(delta,(0,0),2)
L2=L.copy();L2[...,0]=L[...,0]+delta*m*0.92
novo=np.clip(cv2.cvtColor(L2,cv2.COLOR_LAB2RGB),0,1)
o=a.copy();o[y0:y0+H,x0:x0+W]=np.where((m>0.004)[...,None],novo,c)
q=p.replace('_v4.png','_v5.png').replace('_v3.png','_v5.png')
with open(q,'xb') as f: Image.fromarray(np.round(o*255).astype(np.uint8)).save(f,'PNG')
open('sala_mestre.txt','w',encoding='utf-8').write(q)
b=Image.fromarray(np.round(o*255).astype(np.uint8))
f=Image.new('RGB',(2210,1000),(255,0,0));f.paste(Image.fromarray(np.round(a*255).astype(np.uint8)).crop((1270,1340,1490,1540)).resize((1100,1000),Image.BICUBIC),(0,0));f.paste(b.crop((1270,1340,1490,1540)).resize((1100,1000),Image.BICUBIC),(1110,0));f.save('sombra_cmp.jpg',quality=95)
b.save('96222_sala_grafite.jpg',quality=95)
print('delta max',float((delta*m).max()))
