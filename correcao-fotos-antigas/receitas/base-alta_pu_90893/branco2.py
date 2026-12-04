# fundo 100% branco na frente aprovada, mantendo sombra de contato suave
import os,numpy as np,cv2
S='C:/Users/USER/AppData/Local/Temp/claude/24e6ce73db33f066/58790aa4-2b5c-4086-ac1d-2a88d482fac1/scratchpad'
src=open('saida_frente3.txt',encoding='utf8').read().strip()
im=cv2.imdecode(np.fromfile(src,np.uint8),1);h,w=im.shape[:2]
lab=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype(np.float32);L,b=lab[...,0],lab[...,2]-128
# estofado = creme (b alto); ferro = escuro
bg_b=np.median(b[:150])
cream=((b-bg_b)>7).astype(np.uint8)
dark=(L<95).astype(np.uint8)
def clean(m,k,minA):
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((k,k),np.uint8))
    n,l,st,_=cv2.connectedComponentsWithStats(m)
    return np.isin(l,[i for i in range(1,n) if st[i,4]>minA]).astype(np.uint8)
cream=clean(cream,7,20000)
cs,_=cv2.findContours(cream,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
fill=np.zeros_like(cream);cv2.drawContours(fill,cs,-1,1,-1)
# buracos neutros grandes (fundo visto por dentro) continuam fundo
holes=clean(((fill==1)&((b-bg_b)<3)&(L>120)).astype(np.uint8),3,3000)
prod=((fill&(1-holes))|clean(dark,3,1500))
# ajusta a borda ao contorno real
gc=np.full((h,w),cv2.GC_PR_BGD,np.uint8)
gc[prod>0]=cv2.GC_PR_FGD
gc[cv2.dilate(prod,np.ones((15,15),np.uint8))==0]=cv2.GC_BGD
gc[cv2.erode(prod,np.ones((9,9),np.uint8))>0]=cv2.GC_FGD
cv2.grabCut(im,gc,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK)
m=(((gc==1)|(gc==3))|(dark>0)&(prod>0)).astype(np.uint8)
# modelo do fundo (superficie suave) a partir das bordas livres
# fundo branco SEM recorte: nivela o fundo e conserva reflexo e sombra originais
# contorno liso e reflexo sob o assento tratado como chao
m=(cv2.GaussianBlur(m.astype(np.float32),(0,0),3)>0.5).astype(np.uint8)
XA,XB=1305,1480
ya=np.where(m[1000:1330,XA])[0].max()+1000;yb=np.where(m[1000:1330,XB])[0].max()+1000
under=np.zeros((h,w),bool)
for x in range(XA,XB+1):
    y=int(round(ya+(yb-ya)*(x-XA)/(XB-XA)));m[y+1:1450,x]=0;under[y+3:1450,x]=True
yy,xx=np.mgrid[0:h,0:w].astype(np.float32);xx/=w;yy/=h
free=(cv2.dilate(m,np.ones((81,81),np.uint8))==0)&((yy<0.2)|(xx<0.1)|(xx>0.9)|(yy>0.9))
A=np.stack([np.ones_like(xx),xx,yy,xx*xx,xx*yy,yy*yy],-1)
f=im.astype(np.float32);bgm=np.zeros_like(f)
for c in range(3):
    k=np.linalg.lstsq(A[free][::37],f[...,c][free][::37],rcond=None)[0];bgm[...,c]=A@k
r=(f/np.maximum(bgm,1)).mean(-1)
r=cv2.bilateralFilter(r.astype(np.float32),9,0.03,5)
# curva suave: perto de 1 vira branco; sombras e reflexos ficam
v=np.clip(r/0.975,0,1)
v=1-(1-v)*np.clip((1-v)/0.08,0,1)**0.5
# longe da peca, branco puro (transicao larga)
d=cv2.distanceTransform(1-m,cv2.DIST_L2,5)
base_y=np.where(m.any(1))[0].max()/h
fall=np.clip(1-(d-60)/180,0,1)*np.clip((base_y+0.11-yy)/0.09,0,1)*np.clip((yy-0.45)/0.15,0,1)
v=1-(1-v)*cv2.GaussianBlur(fall,(0,0),25)*0.9
bgnew=np.repeat((255*v)[...,None],3,-1)
t=((np.arange(w)-XA)/(XB-XA))[None,:]
lp=v[:,XA-1:XA]*(1-t)+v[:,XB+1:XB+2]*t
v=np.where(under,cv2.GaussianBlur(np.where(under,lp,v).astype(np.float32),(0,0),6),v)
hole=cv2.dilate(under.astype(np.uint8),np.ones((21,21),np.uint8))&(1-cv2.dilate(m,np.ones((5,5),np.uint8)))
src8=np.clip(v*255,0,255).astype(np.uint8);src8[cv2.dilate(m,np.ones((9,9),np.uint8))>0]=0
fillm=((hole>0)|(cv2.dilate(m,np.ones((9,9),np.uint8))>0)).astype(np.uint8)
sm=cv2.blur(src8.astype(np.float32)*(1-fillm),(401,41))/np.maximum(cv2.blur((1-fillm).astype(np.float32),(401,41)),1e-3)
soft_h=cv2.GaussianBlur(hole.astype(np.float32),(0,0),4)
v=v*(1-soft_h)+(sm/255)*soft_h
bgnew=np.repeat((255*v)[...,None],3,-1)
# borda: matte por cor (antisserrilhado natural)
inner=cv2.erode(m,np.ones((7,7),np.uint8));outer=cv2.dilate(m,np.ones((7,7),np.uint8))
band=(outer>0)&(inner==0)
_,lab_=cv2.distanceTransformWithLabels((inner==0).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
tab=np.zeros((lab_.max()+1,3),np.float32);tab[lab_[inner>0]]=f[inner>0]
F=tab[lab_]
dv=F-bgm
a=np.clip((((f-bgm)*dv).sum(-1))/np.maximum((dv*dv).sum(-1),1),0,1)
weak=np.sqrt((dv*dv).sum(-1))<25
soft=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.2)
a=np.where(weak,soft,a)
alpha=inner.astype(np.float32);alpha[band]=a[band]
alpha=cv2.GaussianBlur(alpha,(0,0),0.6)
alpha=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.1)
alpha=np.maximum(alpha,inner.astype(np.float32))[...,None]
# na borda, troca a parcela de cinza pela de branco
edge=np.clip(f+(1-alpha)*(255-bgm),0,255)
wb=np.clip((outer.astype(np.float32)-inner),0,1)[...,None]
out=np.where(outer[...,None]==0,bgnew,np.where(inner[...,None]>0,f,np.where(alpha<0.08,bgnew,edge)))
out=np.clip(out,0,255).astype(np.uint8)
n=os.path.dirname(src)+'/';k=1
while os.path.exists(n+f'Bege_frente45_pe-ferro-alta_branco_v{k}.png'):k+=1
dst=n+f'Bege_frente45_pe-ferro-alta_branco_v{k}.png'
cv2.imencode('.png',out)[1].tofile(dst);open('saida_branco.txt','w',encoding='utf8').write(dst)
cv2.imwrite(S+'/90893_branco2.jpg',out,[1,95])
Z=np.hstack([out[390:840,130:580],out[390:840,1450:1900],out[1100:1550,1200:1650],out[1250:1700,120:570]])
cv2.imwrite(S+'/90893_zoom.jpg',Z,[1,95])
print(dst)
