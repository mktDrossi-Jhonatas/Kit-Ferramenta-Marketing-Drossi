# Bege e Branco do ambiente: cor medida na foto de estudio aprovada (menos a luz da sala), sobre a luz da geracao IA
import numpy as np,sys
from PIL import Image,ImageDraw,ImageFont
def lin(x): return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def srgb(x): x=np.clip(x,0,1); return np.where(x<=.0031308,x*12.92,1.055*x**(1/2.4)-.055)
rd=lambda f:np.array(Image.open(f).convert('RGB'),np.float64)/255
cena=rd('ia/Whisky_ambiente_kit_limpo_v3.png'); B=lin(rd('ia/Bege_ambiente_kit_2k_14c5mO_v1.png'))
m=np.array(Image.open('previas/masc.png').convert('L'),np.float64)/255
# em LAB: desloca a cor mediana para o alvo e mantem a variacao da foto (luz, reflexo, sombra quente)
import cv2
IA=rd('ia/Bege_ambiente_kit_2k_14c5mO_v1.png').astype(np.float32)
lab=cv2.cvtColor(IA,cv2.COLOR_RGB2LAB); med=np.median(lab[m>.99],0)
#         cor alvo (mediana)  contraste L  variacao de cor  joelho  teto
CORES={'Bege':((183,170,148),.92,.60,82,91),'Branco':((189,186,178),.70,.25,81,88)}
for c,(rgb,k,kc,joelho,teto) in CORES.items():
    t=cv2.cvtColor(np.float32([[rgb]])/255,cv2.COLOR_RGB2LAB)[0,0]
    L=t[0]+(lab[...,0]-med[0])*k
    L=np.where(L>joelho,joelho+(teto-joelho)*np.tanh((L-joelho)/(teto-joelho)),L)
    o=np.dstack([L,t[1]+(lab[...,1]-med[1])*kc,t[2]+(lab[...,2]-med[2])*kc]).astype(np.float32)
    o=np.clip(cv2.cvtColor(o,cv2.COLOR_LAB2RGB),0,1)
    o=cena*(1-m[...,None])+o*m[...,None]
    Image.fromarray(np.uint8(np.clip(o*255+.5,0,255))).save(f'previas_v2/{c}.jpg',quality=95,subsampling=0)
    x=np.array(Image.open(f'previas_v2/{c}.jpg'))[m>.99]; print(c,np.median(x,0),np.percentile(x,[5,99],axis=0).tolist())
F=ImageFont.truetype('arialbd.ttf',40)
Z=Image.new('RGB',(2400,1265),'white');D=ImageDraw.Draw(Z)
for i,c in enumerate(['Whisky','Bege','Camel','Branco','Preto','Verde']):
    x,y=(i%3)*800,(i//3)*635;D.text((x+15,y+6),'Whisky / Nozes' if c=='Whisky' else c,fill='black',font=F)
    Z.paste(Image.open(f'previas_v2/{c}.jpg').crop((130,780,1950,2040)).resize((796,551),Image.LANCZOS),(x+2,y+55))
Z.save(sys.argv[1],quality=93)
# Bege e Branco grandes, com a foto de estudio ao lado
S='../base-alta_poltrona_90889/previas/'
C=Image.new('RGB',(2200,2*760+120),'white');D=ImageDraw.Draw(C)
for i,c in enumerate(['Bege','Branco']):
    y=i*820; D.text((15,y+8),c+' no ambiente',fill='black',font=F); D.text((1500,y+8),c+' no estúdio (aprovado)',fill='black',font=F)
    C.paste(Image.open(f'previas_v2/{c}.jpg').crop((130,780,1950,2040)).resize((1465,1014)).resize((1465,1014)).crop((0,0,1465,1014)).resize((1084,750),Image.LANCZOS),(0,y+60))
    C.paste(Image.open(S+f'{c}_frente45.jpg').convert('RGB').resize((750,750),Image.LANCZOS),(1450,y+60))
C.crop((0,0,2200,1640)).save(sys.argv[2],quality=93)
