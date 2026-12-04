# apaga as lasquinhas creme (resto do Bege) na juncao do assento com os pes, nas 12 fotos coloridas
import json,glob,numpy as np,cv2
from PIL import Image
G=json.load(open('ajf.json',encoding='utf-8'));A=json.load(open('ajc.json',encoding='utf-8'));E=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
for t,D,boxes in (('frente45',G,[(1240,1390,1440,1520),(760,1260,1120,1440)]),('costas45',A,[(1220,1180,1540,1300)])):
    cob=np.array(Image.open(f'm_{t}_suave.png').convert('L')).astype(np.float32)/255
    for c,p in D.items():
        a=np.array(Image.open(p).convert('RGB'));L=cv2.cvtColor(a.astype(np.float32)/255,cv2.COLOR_RGB2LAB);C=np.hypot(L[...,1],L[...,2])
        madeira=((C>22)&(L[...,0]<80)).astype(np.uint8);tec=(cob>0.5).astype(np.uint8)
        zona=np.zeros(tec.shape,bool)
        for x0,y0,x1,y1 in boxes:zona[y0:y1,x0:x1]=True
        r=zona&(cv2.dilate(tec,E(15))>0)&(cv2.dilate(madeira,E(13))>0)&(cob<0.9)&(L[...,0]>52)&(C<26)
        r=cv2.dilate(r.astype(np.uint8),E(3))
        o=cv2.inpaint(a,r*255,4,cv2.INPAINT_TELEA)
        q=p.replace('_b.jpg','_c.jpg') if p.endswith('_b.jpg') else p
        Image.fromarray(o).save(q,quality=95,subsampling=0);D[c]=q
        print(t,c,int(r.sum()))
    json.dump(D,open('ajf.json' if t=='frente45' else 'ajc.json','w',encoding='utf-8'),ensure_ascii=False)
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/m50990/'
W=Image.new('RGB',(2010,500),(255,0,0))
for k,(p,b) in enumerate([(G['Marrom'],(760,1200,1060,1500)),(G['Marrom'],(1150,1280,1450,1580)),(A['Marrom'],(1150,1120,1450,1420)),(A['Preto'],(1300,1100,1600,1400))]):
    W.paste(Image.open(p).crop(b).resize((500,500),Image.NEAREST),(k*503,0))
W.save(S+'zoom.jpg',quality=95)
