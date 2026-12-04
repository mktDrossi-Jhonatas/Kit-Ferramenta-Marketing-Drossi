# costas da 102582: base dourada -> preta (metodo base.py da 46929) no Bege; as outras cores recebem o mesmo pe/piso
import glob,json,os,numpy as np,cv2
from PIL import Image
def d(p): return glob.glob('W:/2026/Corre*/_site/'+p)[0].replace(chr(92),'/')+'/'
E=d('Elisa/102582 *'); A=d('Marisa/111439 *')
el=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
def inpinta(img,conhecido,s):
    out=np.zeros_like(img); falta=np.ones(conhecido.shape,bool)
    for sg in (s,s*3,s*9):
        w=cv2.GaussianBlur(conhecido.astype(np.float32),(0,0),sg); n=cv2.GaussianBlur(img*conhecido[...,None],(0,0),sg)
        ok=falta&(w>0.02); out[ok]=(n/np.maximum(w,1e-6)[...,None])[ok]; falta&=~ok
    out[falta]=img[falta]; return out
F={'Bege':'Bege_costas45_aberto_runkyH0i4_1_v1.png','Cinza':'Cinza_costas45_recolor_rcmwml_v1.jpg','Grafite':'Grafite_costas45_recolor_rcmwml_v1.jpg','Pistache':'Verde-Pistache_costas45_recolor_rcmwml_v1.jpg','Mostarda':'Mostarda_costas45_recolor_rcmwml_v1.jpg','Terra':'Terra_costas45_recolor_rcmwml_v1.jpg','Verde':'Verde_costas45_recolor_rcmwml_v1.jpg'}
I=np.array(Image.open(E+'_novas/'+F['Bege']).convert('RGB'),np.float32)/255; H,W=I.shape[:2]
cob=np.array(Image.open('../../data/mascaras/elisa-54___novas_Bege_costas45_aberto_runkyH0i4_1_v1.png.png').convert('L').resize((W,H)),np.float32)/255
tec=cob
L=cv2.cvtColor(I,cv2.COLOR_RGB2LAB); chroma=L[...,2]
m=((chroma>15)&(L[...,0]<82)&(cv2.erode((cob>0.5).astype(np.uint8),el(5))==0)).astype(np.uint8); m[:int(H*0.45)]=0
m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,el(5))
n,lab,st,_=cv2.connectedComponentsWithStats(m); m=np.isin(lab,[k for k in range(1,n) if st[k,4]>200]).astype(np.uint8)
Image.fromarray(m*255).save('m_base_costas.png')
ouro=float(np.median(chroma[cv2.erode(m,el(3))>0]))
nucleo=(cv2.erode(m,el(3))>0)&(chroma>ouro*0.6); zona=cv2.dilate(m,el(7))>0
fora=(~zona)|((chroma<12)&(cv2.erode(m,el(3))==0))
Fo=inpinta(I,nucleo,1.2); B=inpinta(I,fora&(cv2.dilate(m,el(3))==0),2.0)
dif=Fo-B; a=np.clip(((I-B)*dif).sum(2)/np.maximum((dif**2).sum(2),1e-3),0,1)
cb=cv2.cvtColor(B.astype(np.float32),cv2.COLOR_RGB2LAB)[...,2]; cf=cv2.cvtColor(Fo.astype(np.float32),cv2.COLOR_RGB2LAB)[...,2]
ac=np.clip((chroma-cb)/np.maximum(cf-cb,6),0,1)
a=np.clip((np.minimum(a,ac*1.25+0.05)-0.04)/0.92,0,1); a=np.where(nucleo,1,a)*zona
LF=cv2.cvtColor(Fo.astype(np.float32),cv2.COLOR_RGB2LAB)[...,0]; med=float(np.median(L[...,0][nucleo]))
Ln=np.clip(22.5+(LF-med)*0.30,12,38)
Fn=cv2.cvtColor(np.dstack([Ln,np.full_like(Ln,-0.2),np.full_like(Ln,-0.8)]).astype(np.float32),cv2.COLOR_LAB2RGB)
Fn=np.where(nucleo[...,None],Fn+(I-cv2.GaussianBlur(I,(0,0),0.8))*0.25,Fn)
out=np.where(nucleo[...,None],Fn,I+a[...,None]*(Fn-Fo))
o=cv2.cvtColor(np.clip(out,0,1).astype(np.float32),cv2.COLOR_RGB2LAB)
perto=cv2.GaussianBlur((cv2.dilate(m,el(21))>0).astype(np.float32),(0,0),3)*np.clip(1-cv2.dilate(tec,el(3))*1.2,0,1)
amarelo=np.clip((o[...,2]-2)/8,0,1)*perto
o[...,2]*=1-amarelo*0.9; o[...,1]*=1-amarelo*0.6
bege=np.clip(cv2.cvtColor(o,cv2.COLOR_LAB2RGB),0,1)
# regiao do pe e piso, fora do tecido
reg=cv2.GaussianBlur((cv2.dilate(m,el(23))>0).astype(np.float32),(0,0),3)*np.clip(1-cv2.dilate(tec,el(3))*1.2,0,1)
reg=np.maximum(reg,(cv2.GaussianBlur(a.astype(np.float32),(0,0),0.5)>0.05)*np.clip(a*3,0,1)*(1-tec))
reg=np.maximum(reg,cv2.GaussianBlur((cv2.dilate((a>0.35).astype(np.uint8),el(3))>0).astype(np.float32),(0,0),0.5)*(cv2.dilate(m,el(3))>0))
os.makedirs('costas_preta',exist_ok=True)
for c,f in F.items():
    if c=='Bege': r=bege
    else:
        x=np.array(Image.open(E+'_novas/'+f).convert('RGB'),np.float32)/255
        r=x*(1-reg[...,None])+bege*reg[...,None]
    Image.fromarray(np.round(np.clip(r,0,1)*255).astype(np.uint8)).save(f'costas_preta/{c}.png')
print('ouro',round(ouro,1),'pixels ferro',int((a>0.5).sum()))
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/k111439/'
z=Image.new('RGB',(2048,1024),'white'); z.paste(Image.open(E+'_novas/'+F['Bege']).convert('RGB'),(0,0)); z.paste(Image.open('costas_preta/Bege.png'),(1024,0)); z.save(S+'costas_base.jpg',quality=94)
z=Image.new('RGB',(1800,700),'white')
for i,c in enumerate(['Bege','Mostarda','Verde']): z.paste(Image.open(f'costas_preta/{c}.png').crop((80,520,480,980)).resize((600,690),Image.LANCZOS),(i*600,0))
z.save(S+'costas_base_zoom.jpg',quality=95)
