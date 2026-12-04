# Branco derivado do Bege gerado por IA: razao linear entre as cores (preserva luz, reflexo e grao)
import numpy as np,sys
from PIL import Image,ImageDraw,ImageFont
def lin(x): return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def srgb(x): x=np.clip(x,0,1); return np.where(x<=.0031308,x*12.92,1.055*x**(1/2.4)-.055)
base=np.array(Image.open('ia/Bege_ambiente_kit_2k_14c5mO_v1.png').convert('RGB'),np.float64)/255
m=np.array(Image.open('previas/masc.png').convert('L'),np.float64)/255
cena=np.array(Image.open('ia/Whisky_ambiente_kit_limpo_v3.png').convert('RGB'),np.float64)/255
B=lin(base); Y=np.array([.2126,.7152,.0722])
L=B@Y; ref=np.median(L[m>.99])
# tom unico a partir da luminancia (sem ruido de cor nem borda azulada)
L2=.54*np.power(np.maximum(L,0)/ref,.78)
L2=np.where(L2>.62,.62+.22*np.tanh((L2-.62)/.22),L2)
alvo=np.array([1.045,1.0,.915]); alvo=alvo/(alvo@Y)
o=L2[...,None]*alvo
o=cena*(1-m[...,None])+srgb(o)*m[...,None]
Image.fromarray(np.uint8(np.clip(o*255+.5,0,255))).save('previas_v2/Branco.jpg',quality=95,subsampling=0)
Image.fromarray(np.uint8(np.clip((cena*(1-m[...,None])+base*m[...,None])*255+.5,0,255))).save('previas_v2/Bege.jpg',quality=95,subsampling=0)
F=ImageFont.truetype('arialbd.ttf',40)
Z=Image.new('RGB',(2400,1265),'white');D=ImageDraw.Draw(Z)
for i,c in enumerate(['Whisky','Bege','Camel','Branco','Preto','Verde']):
    x,y=(i%3)*800,(i//3)*635;D.text((x+15,y+6),'Whisky / Nozes' if c=='Whisky' else c,fill='black',font=F)
    Z.paste(Image.open(f'previas_v2/{c}.jpg').crop((130,780,1950,2040)).resize((796,551),Image.LANCZOS),(x+2,y+55))
Z.save(sys.argv[1],quality=93)
Image.open('previas_v2/Branco.jpg').crop((220,880,1920,1850)).save(sys.argv[2],quality=93)
