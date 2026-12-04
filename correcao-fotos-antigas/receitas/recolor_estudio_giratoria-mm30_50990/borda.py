# tira a franja creme do contorno (resto do Bege contra o fundo) nas 12 fotos coloridas; grava ajc/ e atualiza ajc.json / ajf.json
import json,glob,os,numpy as np,cv2
from PIL import Image
d=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/50990 *')[0]+'/'
R=json.load(open('rec.json',encoding='utf-8'));A=json.load(open('ajc.json',encoding='utf-8'));F={};C={}
E=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
for key,rel in R.items():
    c,t=key.split('|');p=d+rel if t=='frente45' else A[c]
    a=np.array(Image.open(p).convert('RGB'));L=cv2.cvtColor(a.astype(np.float32)/255,cv2.COLOR_RGB2LAB)
    cob=np.array(Image.open(f'm_{t}_suave.png')).astype(np.float32)/255
    solido=(cob>0.5).astype(np.uint8);largo=cv2.dilate(solido,E(15))
    anel=(largo>0)&(cob<0.98)
    val=(cv2.dilate((cob>0.002).astype(np.uint8),E(15))==0).astype(np.float32)
    num=cv2.GaussianBlur(a.astype(np.float32)*val[...,None],(0,0),14);den=cv2.GaussianBlur(val,(0,0),14)
    fundo=num/np.maximum(den,1e-4)[...,None]
    fl=cv2.cvtColor(fundo/255,cv2.COLOR_RGB2LAB)
    chroma=np.hypot(L[...,1],L[...,2])
    w=anel*np.clip((chroma-1.0)/1.5,0,1)*np.clip((L[...,0]-82)/6,0,1)*np.clip((30-L[...,2])/5,0,1)*np.clip((fl[...,0]-85)/5,0,1)
    w=cv2.GaussianBlur(w.astype(np.float32),(0,0),0.6)*(largo>0)*(1-np.clip(cob,0,1))**0.3
    o=a*(1-w[...,None])+fundo*w[...,None]
    q=f"ajc/{c.replace(' ','-')}_{t}_b.jpg";Image.fromarray(np.clip(np.round(o),0,255).astype(np.uint8)).save(q,quality=95,subsampling=0)
    (F if t=='frente45' else C)[c]=q
json.dump(F,open('ajf.json','w',encoding='utf-8'),ensure_ascii=False);json.dump(C,open('ajc.json','w',encoding='utf-8'),ensure_ascii=False)
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/m50990/'
W=Image.new('RGB',(2010,500),(255,0,0));co=Image.open(C['Preto']);fr=Image.open(F['Preto'])
for k,(im,b) in enumerate([(co,(120,620,370,870)),(co,(900,450,1150,700)),(fr,(150,550,400,800)),(fr,(1650,650,1900,900))]):W.paste(im.crop(b).resize((500,500),Image.NEAREST),(k*503,0))
W.save(S+'zoom.jpg',quality=95)
