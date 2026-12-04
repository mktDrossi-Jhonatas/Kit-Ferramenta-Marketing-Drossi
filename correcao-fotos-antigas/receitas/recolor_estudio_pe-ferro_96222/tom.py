# iguala o Bege ao tom da 96265 aprovada (só o tecido, curva de gama + deslocamento a,b); grava prévia
import json,glob,sys,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
d=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/96222 *')[0]+'/';f=json.load(open('fontes.json'))['frente45']
cob=np.array(Image.open('m_frente45_suave.png')).astype(np.float32)/255
nuc=cv2.erode((cob>0.99).astype(np.uint8),np.ones((5,5),np.uint8));fx=cv2.dilate((cob>0.002).astype(np.uint8),np.ones((9,9),np.uint8))
rgb=np.array(Image.open(d+f).convert('RGB'));enc=cv2.inpaint(rgb,(1-nuc).astype(np.uint8),5,cv2.INPAINT_TELEA).astype(np.float32)/255
L=cv2.cvtColor(enc,cv2.COLOR_RGB2LAB);med=np.median(cv2.cvtColor(rgb.astype(np.float32)/255,cv2.COLOR_RGB2LAB)[nuc>0],0)
alvo=np.array([75.0,3.8,13.0]);g=np.log(alvo[0]/100)/np.log(med[0]/100);L[...,0]=100*np.clip(L[...,0]/100,0,1)**g;L[...,1:]+=(alvo[1:]-med[1:])
novo=np.clip(cv2.cvtColor(L,cv2.COLOR_LAB2RGB),0,1);fin=np.clip(rgb/255.0+cob[...,None]*(novo-enc),0,1)
Image.fromarray(np.round(fin*255).astype(np.uint8)).save('Bege_frente45_tom.jpg',quality=95,subsampling=0)
print(np.median(cv2.cvtColor(fin.astype(np.float32),cv2.COLOR_RGB2LAB)[nuc>0],0).round(1))
ft=ImageFont.truetype('arialbd.ttf',30);F=Image.new('RGB',(3092,1060),(60,60,60));dr=ImageDraw.Draw(F)
for k,(t,p) in enumerate([('96222 como veio',d+f),('96222 no tom da 96265','Bege_frente45_tom.jpg'),('96265 aprovada',open('../m96265/saida_frente45.txt',encoding='utf-8').read())]):
    F.paste(Image.open(p).convert('RGB').resize((1024,1024),Image.LANCZOS),(k*1034,36));dr.text((k*1034+8,3),t,fill='white',font=ft)
F.save('cmp_tom.jpg',quality=93)
