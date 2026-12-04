# suaviza as manchas "de nuvem" do suede nas costas (so luminosidade, preserva grao e costuras)
import numpy as np,cv2
from PIL import Image
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/m90003/'
def lab(p): return cv2.cvtColor(np.array(Image.open(p).convert('RGB')).astype(np.float32)/255,cv2.COLOR_RGB2LAB)
def forca(L,m):
    mm=cv2.erode((m>250).astype(np.uint8),np.ones((41,41),np.uint8))>0
    w=(m>250).astype(np.float32)
    g=lambda s:cv2.GaussianBlur(L*w,(0,0),s)/np.maximum(cv2.GaussianBlur(w,(0,0),s),1e-4)
    d=(g(5)-g(30))[mm];d=d[np.abs(d)<6];return float(d.std())
L=lab(S+'Bege_costas45_banco.jpg');m=np.array(Image.open('m_costas45_suave.png'))
cob=m.astype(np.float32)/255
f=lab(S+'Bege_frente45_alinhada.jpg')[...,0];mf=np.array(Image.open('m_frente45_suave.png'))
d9='W:/2026/Dmov/Correções de Fotos/Marisa/50990 - '
import glob
r=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/50990 *')[0]+'/_novas/Bege_costas45_2k_5O76QO_banco_v1.jpg'
mr=np.array(Image.open('../recolor_estudio_giratoria-mm30_50990/m_costas45_suave.png'))
print('antes',round(forca(L[...,0],m),2),'frente',round(forca(f,mf),2),'costas 50990',round(forca(lab(r)[...,0],mr),2))
l=L[...,0];w=(m>250).astype(np.float32)
enc=cv2.inpaint(np.clip(l*2.55,0,255).astype(np.uint8),(1-w).astype(np.uint8),3,cv2.INPAINT_TELEA).astype(np.float32)/2.55
enc=np.where(w>0,l,enc)
fino=cv2.GaussianBlur(enc,(0,0),3)
peq=cv2.resize(fino,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA)
base=cv2.bilateralFilter(peq,0,5.0,9.0);base=cv2.bilateralFilter(base,0,4.0,9.0)
base=cv2.resize(base,(l.shape[1],l.shape[0]),interpolation=cv2.INTER_CUBIC)
b=fino-base;b=b*np.exp(-(b/5.0)**4)
Ln=L.copy();Ln[...,0]=l-0.6*b*cob
a=np.array(Image.open(S+'Bege_costas45_banco.jpg').convert('RGB')).astype(np.float32)/255
delta=np.clip(cv2.cvtColor(Ln,cv2.COLOR_LAB2RGB),0,1)-np.clip(cv2.cvtColor(L,cv2.COLOR_LAB2RGB),0,1)
o=np.clip(a+delta*(cob>0.002)[...,None],0,1)
Image.fromarray(np.round(o*255).astype(np.uint8)).save(S+'Bege_costas45_suave.jpg',quality=95,subsampling=0)
print('depois',round(forca(lab(S+'Bege_costas45_suave.jpg')[...,0],m),2))
z=Image.new('RGB',(2410,1200),'red')
for k,n in enumerate(['Bege_costas45_banco.jpg','Bege_costas45_suave.jpg']): z.paste(Image.open(S+n).crop((150,150,1900,1750)).resize((1200,1097),Image.LANCZOS),(k*1210,0))
z.save(S+'ver_manchas.jpg',quality=93)
