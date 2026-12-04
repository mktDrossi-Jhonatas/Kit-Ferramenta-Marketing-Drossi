# base dourada -> preta sem "limpeza" de pixels: em cada pixel troca só a parte que é ferro (alfa medido na própria foto), o resto fica idêntico ao original
from PIL import Image
import numpy as np, cv2, glob
g=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/46950 *')[0]+'/_novas/'
orig={'frente45':g+'Bege_frente45_aberto_runiDcvY5_1_semcostura_v2.png','costas45':g+'Bege_costas45_elisa88140_lisa_v1.png'}
el=lambda d:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(d,d))
def inpinta(img,conhecido,s):   # média local só dos pixels conhecidos (várias escalas)
    out=np.zeros_like(img); falta=np.ones(conhecido.shape,bool)
    for sg in (s,s*3,s*9):
        w=cv2.GaussianBlur(conhecido.astype(np.float32),(0,0),sg); n=cv2.GaussianBlur(img*conhecido[...,None],(0,0),sg)
        ok=falta&(w>0.02); out[ok]=(n/np.maximum(w,1e-6)[...,None])[ok]; falta&=~ok
    out[falta]=img[falta]; return out
for t,p in orig.items():
    I=np.array(Image.open(p).convert('RGB')).astype(np.float32)/255
    L=cv2.cvtColor(I,cv2.COLOR_RGB2LAB)
    m=(np.array(Image.open(f'base_{t}.png').convert('L').resize((I.shape[1],I.shape[0])))>127).astype(np.uint8)
    chroma=L[...,2]
    ouro_med=float(np.median(chroma[cv2.erode(m,el(3))>0]))
    nucleo=(cv2.erode(m,el(3))>0)&(chroma>ouro_med*0.7)                    # miolo do ferro, certamente dourado
    zona=cv2.dilate(m,el(7))>0                                             # até 3 px além da sua máscara
    fora=(~zona)|((chroma<14)&(cv2.erode(m,el(3))==0))                     # amostras de fundo (piso branco / tecido)
    F=inpinta(I,nucleo,1.2); B=inpinta(I,fora&(cv2.dilate(m,el(3))==0),2.0)
    dif=F-B; a=np.clip(((I-B)*dif).sum(2)/np.maximum((dif**2).sum(2),1e-3),0,1)
    # só conta como ferro o que tem cor puxando para o dourado do ferro (o reflexo cinza do piso não entra)
    cb=cv2.cvtColor(B.astype(np.float32),cv2.COLOR_RGB2LAB)[...,2]; cf=cv2.cvtColor(F.astype(np.float32),cv2.COLOR_RGB2LAB)[...,2]
    ac=np.clip((chroma-cb)/np.maximum(cf-cb,6),0,1)
    a=np.clip((np.minimum(a,ac*1.25+0.05)-0.04)/0.92,0,1); a=np.where(nucleo,1,a)*zona
    # ferro preto: mesma luz e sombra do dourado, comprimida
    LF=cv2.cvtColor(F.astype(np.float32),cv2.COLOR_RGB2LAB)[...,0]; med=float(np.median(L[...,0][nucleo]))
    Ln=np.clip(22.5+(LF-med)*0.30,12,38)
    Fn=cv2.cvtColor(np.dstack([Ln,np.full_like(Ln,-0.2),np.full_like(Ln,-0.8)]).astype(np.float32),cv2.COLOR_LAB2RGB)
    Fn=np.where(nucleo[...,None],Fn+(I-cv2.GaussianBlur(I,(0,0),0.8))*0.25,Fn)
    out=np.where(nucleo[...,None],Fn,I+a[...,None]*(Fn-F))
    # tira o amarelado que o ouro deixava no piso/borda em volta (sem mexer no tecido)
    tec=np.array(Image.open(f'm_{t}_suave.png').convert('L').resize((I.shape[1],I.shape[0]))).astype(np.float32)/255
    o=cv2.cvtColor(np.clip(out,0,1).astype(np.float32),cv2.COLOR_RGB2LAB)
    perto=cv2.GaussianBlur((cv2.dilate(m,el(15))>0).astype(np.float32),(0,0),2)*np.clip(1-cv2.dilate(tec,el(3))*1.2,0,1)
    amarelo=np.clip((o[...,2]-2)/8,0,1)*perto
    o[...,2]=o[...,2]*(1-amarelo*0.9); o[...,1]=o[...,1]*(1-amarelo*0.6)
    out=np.clip(cv2.cvtColor(o,cv2.COLOR_LAB2RGB),0,1)
    Image.fromarray(np.round(out*255).astype(np.uint8)).save(f'preta_{t}.png'); print(t,'ouro',round(ouro_med,1),'pixels ferro',int((a>0.5).sum()))
d=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/46929 *')[0]+'/_final/'
Z=Image.new('RGB',(1500,2*430),(190,0,0))
for k,p in enumerate((d+'basecor46950_frente45_Bege_v2.jpg','preta_frente45.png')):
    Z.paste(Image.open(p).convert('RGB').crop((90,610,390,690)).resize((1500,400),Image.BICUBIC),(0,k*430+30))
Z.save('bug.jpg',quality=96)
W=Image.new('RGB',(2058,1024),(190,0,0)); W.paste(Image.open('preta_frente45.png'),(0,0)); W.paste(Image.open('preta_costas45.png'),(1034,0)); W.save('preta.jpg',quality=95)
