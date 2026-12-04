# Branco a partir do Bege gerado (rodar depois de cores.py): neutraliza e clareia so o estofado
import glob,sys,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
al=np.array(Image.open('../../data/mascaras/marisa-25___novas_Grafite_ambiente_sala_2k_BqFFEK_v5.png.png').convert('L').resize((2048,2048)),np.float32)/255
B=np.array(Image.open('previas/Bege_ambiente.jpg').convert('RGB'),np.float32)
lab=cv2.cvtColor((B/255).astype(np.float32),cv2.COLOR_RGB2LAB)
E=cv2.erode(np.uint8(al>.99),np.ones((15,15)))>0
med=np.median(lab[E],0)
# contorno proprio do Bege: GrabCut numa faixa estreita em volta da mascara da sala
k=lambda t:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(t,t))
a8=np.uint8(al>.5)
gm=np.full(a8.shape,cv2.GC_BGD,np.uint8)
gm[cv2.dilate(a8,k(19))>0]=cv2.GC_PR_BGD
gm[a8>0]=cv2.GC_PR_FGD
gm[cv2.erode(a8,k(15))>0]=cv2.GC_FGD
Y,X=slice(950,1950),slice(700,1650)
crop=np.uint8(B[Y,X])[...,::-1].copy();gc=gm[Y,X].copy()
bg_=np.zeros((1,65));fg_=np.zeros((1,65))
cv2.grabCut(crop,gc,None,bg_,fg_,6,cv2.GC_INIT_WITH_MASK)
p=np.zeros(a8.shape,np.uint8);p[Y,X]=np.uint8((gc==cv2.GC_FGD)|(gc==cv2.GC_PR_FGD))*255
p[(lab[...,0]<28)&(np.abs(lab[...,2])<6)]=0   # pes pretos
p=cv2.morphologyEx(p,cv2.MORPH_OPEN,k(5))
p=np.clip((cv2.GaussianBlur(p.astype(np.float32)/255,(0,0),2.2)-.5)*2.4+.5,0,1)
n=lab.copy();L=lab[...,0]
n[...,0]=np.interp(L,[0,20,40,60,75,85,92,100],[0,22,47,70,83,90.5,95,100])
n[...,1]=(lab[...,1]-med[1])*.35+.1;n[...,2]=(lab[...,2]-med[2])*.35+3.2
w=np.clip(cv2.cvtColor(n.astype(np.float32),cv2.COLOR_LAB2RGB),0,1)*255
o=B*(1-p[...,None])+w*p[...,None]
Image.fromarray(np.uint8(np.clip(o+.5,0,255))).save('previas/Branco_ambiente.jpg',quality=95,subsampling=0)
S=sys.argv[1];F=ImageFont.truetype('arialbd.ttf',40)
z=Image.new('RGB',(2400,860),'white');d=ImageDraw.Draw(z)
for k,(t,f) in enumerate((('Branco antes',S+'/branco_antes.jpg'),('Branco novo','previas/Branco_ambiente.jpg'),('Bege (comparar)','previas/Bege_ambiente.jpg'))):
    z.paste(Image.open(f).crop((690,950,1640,1900)).resize((790,790),Image.LANCZOS),(k*805,60));d.text((k*805+10,10),t,fill='black',font=F)
z.save(S+'/96094_branco.jpg',quality=93)
