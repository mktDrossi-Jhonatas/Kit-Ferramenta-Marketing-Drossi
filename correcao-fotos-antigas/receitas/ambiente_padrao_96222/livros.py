# tira as letras falsas das lombadas: interpola cada linha pelos pixels vizinhos da própria lombada + grão; grava v2 nova
import numpy as np,cv2
from PIL import Image
p=open('saida_ambiente_sala.txt',encoding='utf-8').read();a=np.array(Image.open(p).convert('RGB')).astype(np.float32);o=a.copy();rng=np.random.default_rng(3)
for x0,y0,x1,y1 in [(507,1147,613,1161),(623,1147,632,1161),(698,1130,772,1142),(815,1130,830,1144),(682,1148,761,1165),(825,1148,838,1165)]:
    E=a[y0:y1,x0-4:x0].mean(1);D=a[y0:y1,x1:x1+4].mean(1);t=np.linspace(0,1,x1-x0)[None,:,None]
    n=E[:,None,:]*(1-t)+D[:,None,:]*t
    n+=cv2.GaussianBlur(rng.normal(0,2.2,(y1-y0,x1-x0)).astype(np.float32),(0,0),0.6)[...,None]
    al=np.zeros((y1-y0,x1-x0),np.float32);al[1:-1,1:-1]=1;al=cv2.GaussianBlur(al,(0,0),0.8)[...,None]
    o[y0:y1,x0:x1]=a[y0:y1,x0:x1]*(1-al)+n*al
q=p.replace('_v1.png','_v3.png')
with open(q,'xb') as f: Image.fromarray(o.clip(0,255).astype(np.uint8)).save(f,'PNG')
open('sala_mestre.txt','w',encoding='utf-8').write(q)
b=Image.fromarray(o.clip(0,255).astype(np.uint8))
b.crop((470,1105,870,1185)).resize((1600,320),Image.NEAREST).save('livros2.png')
b.save('96222_sala_grafite.jpg',quality=95)
