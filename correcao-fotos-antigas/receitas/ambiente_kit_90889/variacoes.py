# variacoes de Bege e Branco para o usuario escolher (cor, brilho e claridade)
import numpy as np,cv2,sys
from PIL import Image,ImageDraw,ImageFont
rd=lambda f:np.array(Image.open(f).convert('RGB'),np.float32)/255
cena=rd('ia/Whisky_ambiente_kit_limpo_v3.png'); IA=rd('ia/Bege_ambiente_kit_2k_14c5mO_v1.png')
m=np.array(Image.open('previas/masc.png').convert('L'),np.float32)/255
lab=cv2.cvtColor(IA,cv2.COLOR_RGB2LAB); med=np.median(lab[m>.99],0)
# brilho do couro: realca so as luzes largas, sem sair da peca
n=(m>.95).astype(np.float32)
borra=lambda s:cv2.GaussianBlur(lab[...,0]*n,(0,0),s)/np.maximum(cv2.GaussianBlur(n,(0,0),s),1e-3)
luz=np.clip(borra(6)-borra(60),0,None)*n
def faz(rgb,k,kc,joelho,teto,brilho):
    t=cv2.cvtColor(np.float32([[rgb]])/255,cv2.COLOR_RGB2LAB)[0,0]
    L=t[0]+(lab[...,0]-med[0])*k+luz*brilho
    L=np.where(L>joelho,joelho+(teto-joelho)*np.tanh((L-joelho)/(teto-joelho)),L)
    o=np.dstack([L,np.full(L.shape,t[1])+np.clip((t[0]-L)/40,0,1)*1.5,np.full(L.shape,t[2])+np.clip((t[0]-L)/40,0,1)*2.5*(t[2]>6)]).astype(np.float32)
    o=np.clip(cv2.cvtColor(o,cv2.COLOR_LAB2RGB),0,1)
    return np.uint8(np.clip((cena*(1-m[...,None])+o*m[...,None])*255+.5,0,255))
V={'Bege':[((188,171,143),1.0,.65,82,92,.5),((174,159,137),1.0,.55,80,90,.5),((190,178,159),.95,.5,83,92,.5)],
   'Branco':[((194,191,182),.80,.25,84,91,.6),((181,177,168),.85,.25,82,89,.6),((200,193,178),.75,.3,85,92,.5)]}
F=ImageFont.truetype('arialbd.ttf',34)
nomes={'Bege':['1: mais amarelado','2: mais escuro','3: mais claro e neutro'],'Branco':['1: mais claro','2: mais fechado','3: off-white quente']}
Z=Image.new("RGB",(2400,2*(454+55)),"white");D=ImageDraw.Draw(Z)
for j,c in enumerate(V):
    for i,p in enumerate(V[c]):
        a=faz(*p); Image.fromarray(a).save(f'previas_v3/{c}_{i+1}.jpg',quality=95,subsampling=0)
        x,y=i*800,j*509; D.text((x+12,y+8),f'{c} {nomes[c][i]}',fill='black',font=F)
        Z.paste(Image.fromarray(a).crop((220,880,1920,1850)).resize((796,454),Image.LANCZOS),(x+2,y+55))
Z.save(sys.argv[1],quality=93)
