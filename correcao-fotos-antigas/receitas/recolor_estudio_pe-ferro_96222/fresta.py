# tira o resto marrom do Bege na fresta sombreada (encosto x braço) das 6 frentes recoloridas
import json,glob,os,numpy as np,cv2
from PIL import Image
d=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/96222 *')[0]+'/';R=json.load(open('rec.json',encoding='utf-8'));os.makedirs('ajc',exist_ok=True);sai={}
z=np.zeros((2048,2048),np.float32);z[560:840,770:990]=1;z=cv2.GaussianBlur(z,(0,0),4)
f=Image.new('RGB',(6*410,500),(255,0,0))
for k,(c,r) in enumerate((x.split('|')[0],v) for x,v in R.items() if x.endswith('frente45')):
    a=np.array(Image.open(d+r).convert('RGB')).astype(np.float32)/255;L=cv2.cvtColor(a,cv2.COLOR_RGB2LAB)
    fab=np.median(L[(np.array(Image.open('m_frente45_suave.png'))>250)],0)
    w=z*np.clip((22-L[...,0])/8,0,1)*np.clip((np.hypot(L[...,1]-0,L[...,2])-1)/3,0,1)
    alvo=fab[1:]*np.clip(L[...,0]/max(fab[0],8),0,1)[...,None]
    L[...,1:]=L[...,1:]*(1-w[...,None])+alvo*w[...,None]
    o=np.where(z[...,None]>0.01,np.clip(cv2.cvtColor(L,cv2.COLOR_LAB2RGB),0,1),a)
    q=f"ajc/{c.replace(' ','-')}_frente45.jpg";Image.fromarray(np.round(o*255).astype(np.uint8)).save(q,quality=95,subsampling=0);sai[c]=q
    f.paste(Image.open(q).crop((780,540,980,780)).resize((400,480),Image.BICUBIC),(k*410,0))
json.dump(sai,open('ajf.json','w',encoding='utf-8'),ensure_ascii=False);f.save('fresta.jpg',quality=95)
