# tira as letras falsas das lombadas: interpola cada linha pelos pixels vizinhos da própria lombada + grão; grava v2 nova
import numpy as np,cv2
from PIL import Image
p=open('saida_ambiente_sala.txt',encoding='utf-8').read();a=np.array(Image.open(p).convert('RGB')).astype(np.float32);o=a.copy();rng=np.random.default_rng(3)
for x0,y0,x1,y1 in [(599,917,665,932),(700,917,713,932),(618,934,694,948),(711,933,727,947),(1152,909,1226,923),(1232,908,1248,922),(1152,924,1222,937)]:
    E=a[y0:y1,x0-4:x0].mean(1);D=a[y0:y1,x1:x1+4].mean(1);t=np.linspace(0,1,x1-x0)[None,:,None]
    n=E[:,None,:]*(1-t)+D[:,None,:]*t
    n+=cv2.GaussianBlur(rng.normal(0,2.2,(y1-y0,x1-x0)).astype(np.float32),(0,0),0.6)[...,None]
    al=np.zeros((y1-y0,x1-x0),np.float32);al[1:-1,1:-1]=1;al=cv2.GaussianBlur(al,(0,0),0.8)[...,None]
    o[y0:y1,x0:x1]=a[y0:y1,x0:x1]*(1-al)+n*al
q=p.replace('_v1.png','_v3.png')
with open(q,'xb') as f: Image.fromarray(o.clip(0,255).astype(np.uint8)).save(f,'PNG')
open('sala_mestre.txt','w',encoding='utf-8').write(q)
b=Image.fromarray(o.clip(0,255).astype(np.uint8))
f=Image.new('RGB',(1810,293),(180,0,0));f.paste(b.crop((520,890,750,965)).resize((900,293),Image.NEAREST),(0,0));f.paste(b.crop((1060,885,1290,960)).resize((900,293),Image.NEAREST),(910,0));f.save('livros2.png')
