# geral: abaixa o estofado D px (mascara dada) sobre a base. uso (modulo): abaixar(imagem_bgr, mascara_0_1, D)
import cv2, numpy as np
def abaixar(a,m,D,folga=0):
    # folga: apaga tambem uma faixa ACIMA do estofado (borda clara que a mascara nao pegou)
    H,W=a.shape[:2]; k=W/2048; af=a.astype(np.float32); imp=lambda v:max(1,int(round(v*k)))|1
    tirar=cv2.dilate((m>0.02).astype(np.uint8),np.ones((imp(9),)*2,np.uint8))>0
    lab=cv2.cvtColor(af/255,cv2.COLOR_BGR2LAB)
    if folga:
        t8=tirar.astype(np.uint8); lados=cv2.dilate(t8,np.ones((1,7),np.uint8))
        acima=np.zeros_like(t8)
        for d in range(1,folga+1): acima[:-d]|=lados[d:]
        tirar=tirar|((acima>0)&(np.hypot(lab[...,1],lab[...,2])<14))
    fundo=(~(cv2.dilate(tirar.astype(np.uint8),np.ones((imp(7),)*2,np.uint8))>0))&(lab[...,0]>78)&(np.hypot(lab[...,1],lab[...,2])<4)
    enche=np.zeros_like(af); falta=np.ones((H,W),bool)
    for s in (9,25,70,180,420):
        s*=k; peso=cv2.GaussianBlur(fundo.astype(np.float32),(0,0),s)
        cor=cv2.GaussianBlur(af*fundo[...,None],(0,0),s)/np.maximum(peso,1e-6)[...,None]
        q=falta&(peso>0.04); enche[q]=cor[q]; falta&=~q
    ruido=cv2.GaussianBlur(np.random.default_rng(5).normal(0,0.9,(H,W)).astype(np.float32),(0,0),0.6)
    suave=np.maximum(cv2.GaussianBlur(tirar.astype(np.float32),(0,0),max(0.8,1.5*k)),tirar.astype(np.float32))[...,None]
    limpo=af*(1-suave)+(enche+ruido[...,None])*suave
    def mover(x,dy): return cv2.warpAffine(x,np.float32([[1,0,0],[0,1,dy]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    madeira=((np.hypot(lab[...,1],lab[...,2])>12)&(~tirar)).astype(np.float32)
    madeira=cv2.GaussianBlur(madeira,(0,0),max(0.6,k))
    md=mover(m,D)
    acima=cv2.GaussianBlur(mover(md,22*k),(0,0),12*k)
    res=limpo*(1-0.50*acima*madeira*(1-md))[...,None]
    res=res*(1-md[...,None])+mover(af,D)*md[...,None]
    return np.clip(res+0.5,0,255).astype(np.uint8)
