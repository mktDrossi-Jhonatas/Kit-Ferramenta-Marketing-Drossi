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
# contorno liso
m=(cv2.GaussianBlur(m.astype(np.float32),(0,0),2.2)>0.5).astype(np.uint8)
# reflexo falso sob o assento: corta logo abaixo da travessa
XA,XB=1305,1480
ya=np.where(m[1000:1330,XA])[0].max()+1000;yb=np.where(m[1000:1330,XB])[0].max()+1000
under=np.zeros((h,w),bool)
for x in range(XA,XB+1):
    y=int(round(ya+(yb-ya)*(x-XA)/(XB-XA)));m[y+1:1450,x]=0;under[y+1:1470,x]=True
alpha=cv2.GaussianBlur(cv2.resize(cv2.resize(m,(w*2,h*2),interpolation=cv2.INTER_LINEAR).astype(np.float32),(w,h),interpolation=cv2.INTER_AREA),(0,0),0.8)[...,None]
# modelo do fundo (superficie suave) a partir das bordas livres
yy,xx=np.mgrid[0:h,0:w].astype(np.float32);xx/=w;yy/=h
free=cv2.dilate(m,np.ones((81,81),np.uint8))==0
free&=(yy<0.2)|(xx<0.1)|(xx>0.9)|(yy>0.9)
A=np.stack([np.ones_like(xx),xx,yy,xx*xx,xx*yy,yy*yy],-1)
f=im.astype(np.float32);bgm=np.zeros_like(f)
for c in range(3):
    k=np.linalg.lstsq(A[free][::37],f[...,c][free][::37],rcond=None)[0];bgm[...,c]=A@k
r=np.clip((f/np.maximum(bgm,1)).mean(-1),0,1.1)
# sombra: so o que for claramente mais escuro que o fundo
dk=np.clip(0.965-r,0,1)
dk=cv2.GaussianBlur(dk,(0,0),3)
base_y=np.where(m.any(1))[0].max()/h
win=np.clip((yy-0.50)/0.12,0,1)*np.clip((base_y+0.09-yy)/0.07,0,1)
sh=1-np.clip(dk*win*0.75,0,0.6)
bgnew=np.repeat((255*sh)[...,None],3,-1)
t=((np.arange(w)-XA)/(XB-XA))[None,:,None]
lerp=bgnew[:,XA-1:XA]*(1-t)+bgnew[:,XB+1:XB+2]*t
bgnew=np.where(under[...,None],lerp,bgnew)
bl=cv2.GaussianBlur(bgnew.astype(np.float32),(0,0),14)
bgnew=np.where(bl>254.4,255,bl)
out=np.clip(f*alpha+bgnew*(1-alpha),0,255).astype(np.uint8)
n=os.path.dirname(src)+'/';k=1
while os.path.exists(n+f'Bege_frente45_pe-ferro-alta_branco_v{k}.png'):k+=1
dst=n+f'Bege_frente45_pe-ferro-alta_branco_v{k}.png'
cv2.imencode('.png',out)[1].tofile(dst);open('saida_branco.txt','w',encoding='utf8').write(dst)
cv2.imwrite(S+'/90893_branco.jpg',out,[1,92])
cv2.imwrite(S+'/90893_masc.png',cv2.resize((m*255),(1024,1024)))
print(dst,[out[5,5].tolist(),out[-5,-5].tolist()])
