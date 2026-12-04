# remove a haste horizontal que a IA criou no alto da perna esquerda (frente); gratis
import os,numpy as np,cv2
from PIL import Image
f=open('saida_frente45.txt',encoding='utf-8').read().strip()
n=np.array(Image.open(f).convert('RGB'),np.float32)
leg=[(361,262),(362,290),(364,330),(365,385)]            # borda direita da perna (coords do zoom 6x)
cima=[(400,287),(450,299),(500,311),(570,322),(650,331)]  # borda de baixo do estofado
poli=[(346,278)]+cima+[(650,350),(500,355),(410,368),(396,384),(371,392),(366,385),(362,320),(346,295)]
S=4; m=np.zeros((110*S,170*S),np.uint8)
cv2.fillPoly(m,[np.int32([((x/6)*S,(y/6)*S) for x,y in poli])],255)
m=cv2.GaussianBlur(cv2.resize(m,(170,110),interpolation=cv2.INTER_AREA).astype(np.float32)/255,(0,0),0.6)
y0,x0=1210,330; rec=n[y0:y0+110,x0:x0+170]
# fundo: mesma coluna, logo abaixo da haste
fundo=n[y0+70:y0+74,x0:x0+170].mean(0,keepdims=True)
fundo=cv2.GaussianBlur(np.repeat(fundo,110,0),(0,0),0.8)+np.random.default_rng(1).normal(0,0.5,(110,170,1))
n[y0:y0+110,x0:x0+170]=rec*(1-m[...,None])+fundo*m[...,None]
d=f.replace('_v1.png','_v2.png'); assert not os.path.exists(d)
o=Image.fromarray(np.clip(n+0.5,0,255).astype(np.uint8)); o.save(d); open('saida_frente45.txt','w',encoding='utf-8').write(d)
o.crop((330,1210,500,1320)).resize((1020,660),Image.NEAREST).save('C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/e59702d1-136f-4096-baae-953b2a32fd85/scratchpad/stub.png')

# 2) tampa redonda que sobrou na perna e filete dourado na borda do tecido
def mk(p,sig):
    a=np.zeros((110*S,170*S),np.uint8); cv2.fillPoly(a,[np.int32([((x/6)*S,(y/6)*S) for x,y in p])],255)
    return cv2.GaussianBlur(cv2.resize(a,(170,110),interpolation=cv2.INTER_AREA).astype(np.float32)/255,(0,0),sig)
n=np.array(o,np.float32); rec=n[y0:y0+110,x0:x0+170].copy()
a=mk([(292,285),(372,292),(376,392),(292,392)],0.8)
baixo=np.roll(rec,-24,axis=0)                     # mesma perna, 24 px abaixo (inclinacao ~1 px)
baixo=np.roll(baixo,-1,axis=1)
rec=rec*(1-a[...,None])+baixo*a[...,None]
b=mk([(378,286),(450,303),(500,315),(645,332),(645,340),(500,326),(450,314),(378,298)],0.7)
branco=np.roll(rec,-8,axis=0)
rec=rec*(1-b[...,None])+branco*b[...,None]
n[y0:y0+110,x0:x0+170]=rec
o=Image.fromarray(np.clip(n+0.5,0,255).astype(np.uint8)); o.save(d)
o.crop((330,1210,500,1320)).resize((1020,660),Image.NEAREST).save('C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/e59702d1-136f-4096-baae-953b2a32fd85/scratchpad/stub.png')
