# troca de cor separando cor do couro (difusa) e brilho (neutro): preserva luz, reflexo e grao do Whisky
import numpy as np,cv2,sys
from PIL import Image,ImageDraw,ImageFont
base=np.array(Image.open('ia/Whisky_ambiente_kit_limpo_v3.png').convert('RGB'),np.float64)/255
m=np.array(Image.open('previas/masc.png').convert('L'),np.float64)/255   # mascara ja conferida
def lin(x): return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def srgb(x): x=np.clip(x,0,1); return np.where(x<=.0031308,x*12.92,1.055*x**(1/2.4)-.055)
B=lin(base); E=cv2.erode((m>.95).astype(np.uint8),np.ones((9,9),np.uint8))>0
W=np.median(B[E],0)
s=np.clip((B[...,0]-B[...,2])/(W[0]-W[2]),0,None)          # sombreamento
spec=((B[...,0]-s*W[0])+(B[...,2]-s*W[2]))/2               # brilho neutro
verde=B[...,1]-s*W[1]-spec                                 # resto (variacao natural)
S='../base-alta_poltrona_90889/previas/'
ms=np.array(Image.open(S+'masc_frente45.png').convert('L')); fs=np.array(Image.open(S+'ferro_frente45.png').convert('L'))
Es=cv2.erode(((ms>240)&(fs<10)).astype(np.uint8),np.ones((15,15),np.uint8))>0
est=lambda c: np.median(lin(np.array(Image.open(S+f'{c}_frente45.jpg').convert('RGB'),np.float64)/255)[Es],0)
eW=est('Whisky')
nuc=cv2.erode((m>.9).astype(np.uint8),np.ones((5,5),np.uint8)).astype(np.float64)
ext=lambda x:np.where(nuc[...,None]>0,x,cv2.GaussianBlur(x*nuc[...,None],(0,0),3)/np.maximum(cv2.GaussianBlur(nuc,(0,0),3),1e-3)[...,None])
Y=np.array([.2126,.7152,.0722])
for c in ['Bege','Camel','Branco','Preto','Verde']:
    T=W*est(c)/eW
    # a sala e mais escura que o estudio: cores claras nao passam de um teto de luz
    teto={'Bege':.62,'Branco':.74}.get(c)
    if teto and T@Y>teto: T=T*teto/(T@Y)
    k=(T@Y)/(W@Y)
    brilho=spec*np.clip(.55+.45*k,.5,1.0) if k<1 else spec
    o=s[...,None]*T+brilho[...,None]+(verde*min(k,1.5))[...,None]*np.array([0,1,0])
    o=np.clip(o,0,None)
    if c in('Bege','Branco'):
        # claro: tom unico (sem lado cinza-rosado) e sombra mais aberta
        L_=o@Y; ref=np.median(L_[E]); L_=(.62 if c=='Bege' else .74)*np.power(np.maximum(L_,0)/ref,.72)+np.clip(spec,0,None)*.8; L_=np.where(L_>.72,.72+.22*np.tanh((L_-.72)/.22),L_)
        cor=T/(T@Y)
        if c=='Branco': cor=cor*.15+np.array([1.02,1.0,.955])*.85
        if c=='Bege': cor=cor*.5+np.array([1.09,.995,.80])*.5
        fundo=np.clip(L_/.62,0,1.2)[...,None]
        cor=cor*(.9+.1*fundo)+(np.array([1.08,.99,.86])*(1-np.clip(fundo,0,1)))*.1
        o=L_[...,None]*cor/ (cor@Y)[...,None]
    o=np.where(o>.7,.7+.28*np.tanh((o-.7)/.28),o)          # sem estourar
    o=base*(1-m[...,None])+ext(srgb(o))*m[...,None]
    Image.fromarray(np.uint8(np.clip(o*255+.5,0,255))).save(f'previas_v2/{c}.jpg',quality=95,subsampling=0)
Image.open('previas/Whisky.jpg').save('previas_v2/Whisky.jpg',quality=95,subsampling=0)
Image.open('previas/Whisky.jpg').save('previas_v2/Nozes.jpg',quality=95,subsampling=0)
F=ImageFont.truetype('arialbd.ttf',40);T_=800
Wd=Image.new('RGB',(3*T_,2*(T_+55)),'white');D=ImageDraw.Draw(Wd)
for i,c in enumerate(['Whisky','Bege','Camel','Branco','Preto','Verde']):
    x,y=(i%3)*T_,(i//3)*(T_+55);D.text((x+15,y+6),'Whisky e Nozes' if c=='Whisky' else c,fill='black',font=F)
    Wd.paste(Image.open(f'previas_v2/{c}.jpg').crop((130,780,1950,1900)).resize((800,492),Image.LANCZOS),(x,y+55+0))
Z=Image.new('RGB',(2400,2*600+110),'white');D=ImageDraw.Draw(Z)
for i,c in enumerate(['Whisky','Bege','Camel','Branco','Preto','Verde']):
    x,y=(i%3)*800,(i//3)*655;D.text((x+15,y+6),'Whisky / Nozes' if c=='Whisky' else c,fill='black',font=F)
    Z.paste(Image.open(f'previas_v2/{c}.jpg').crop((130,780,1950,2040)).resize((796,551),Image.LANCZOS),(x+2,y+55))
Z.crop((0,0,2400,1265)).save(sys.argv[1],quality=93)
