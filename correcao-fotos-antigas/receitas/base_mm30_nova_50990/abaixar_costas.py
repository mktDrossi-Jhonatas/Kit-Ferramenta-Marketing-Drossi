# abaixa o estofado das costas sobre a base atual para esconder o centro. uso: python abaixar_costas.py D1 D2 D3
import cv2, numpy as np, glob, sys
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/base_mm30/'
def ler(p,f=1): return cv2.imdecode(np.fromfile(p,np.uint8),f)
d=glob.glob('W:/2026/Corre*/_site/*/50990 *')[0].replace(chr(92),'/')
a=ler(d+'/_novas/Bege_costas45_2k_5O76QO_banco_v1.jpg'); H,W=a.shape[:2]; af=a.astype(np.float32)
m=ler('../recolor_estudio_giratoria-mm30_50990/m_costas45_suave.png',0).astype(np.float32)/255
# 1) fundo sem o estofado: preenche com o fundo vizinho (so pixels claros e neutros)
tirar=cv2.dilate((m>0.02).astype(np.uint8),np.ones((9,9),np.uint8))>0
lab=cv2.cvtColor(af/255,cv2.COLOR_BGR2LAB)
fundo=(~(cv2.dilate(tirar.astype(np.uint8),np.ones((7,7),np.uint8))>0))&(lab[...,0]>78)&(np.hypot(lab[...,1],lab[...,2])<4)
enche=np.zeros_like(af); falta=np.ones((H,W),bool)
for s in (9,25,70,180,420):
    peso=cv2.GaussianBlur(fundo.astype(np.float32),(0,0),s)
    cor=cv2.GaussianBlur(af*fundo[...,None],(0,0),s)/np.maximum(peso,1e-6)[...,None]
    k=falta&(peso>0.04); enche[k]=cor[k]; falta&=~k
ruido=cv2.GaussianBlur(np.random.default_rng(5).normal(0,0.9,(H,W)).astype(np.float32),(0,0),0.6)
suave=cv2.GaussianBlur(tirar.astype(np.float32),(0,0),1.5)
suave=np.maximum(suave,tirar.astype(np.float32))[...,None]
limpo=af*(1-suave)+(enche+ruido[...,None])*suave
def mover(x,dy): return cv2.warpAffine(x,np.float32([[1,0,0],[0,1,dy]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
madeira=((np.hypot(lab[...,1],lab[...,2])>12)&(~tirar)).astype(np.float32)
madeira=cv2.GaussianBlur(madeira,(0,0),1.0)
def montar(D):
    md=mover(m,D); est=mover(af,D)
    # sombra do assento sobre a madeira, logo abaixo da nova borda
    acima=cv2.GaussianBlur(mover(md,22),(0,0),12)
    fator=1-0.50*acima*madeira*(1-md)
    res=limpo*fator[...,None]
    res=res*(1-md[...,None])+est*md[...,None]
    return np.clip(res+0.5,0,255).astype(np.uint8)
Ds=[int(v) for v in sys.argv[1:]]
saidas=[('Atual',a)]
for D in Ds:
    r=montar(D); cv2.imwrite(S+'50990_costas_abaixada_%d.jpg'%D,r,[1,95]); saidas.append(('Abaixada %d px'%D,r))
def q(i,t,h):
    i=cv2.resize(i,(int(i.shape[1]*h/i.shape[0]),h),interpolation=cv2.INTER_AREA); f=np.full((h+50,i.shape[1],3),255,np.uint8); f[50:]=i
    cv2.putText(f,t,(14,35),0,0.9,(0,0,0),2,cv2.LINE_AA); return f
def fila(l):
    o=[]
    for c in l: o+=[c,np.full((c.shape[0],10,3),60,np.uint8)]
    return np.hstack(o[:-1])
cv2.imwrite(S+'50990_costas_abaixar_comparar.jpg',fila([q(i,t,700) for t,i in saidas]),[1,93])
cv2.imwrite(S+'50990_costas_abaixar_zoom.jpg',fila([q(i[1050:1600,650:1550],t,500) for t,i in saidas]),[1,93])
