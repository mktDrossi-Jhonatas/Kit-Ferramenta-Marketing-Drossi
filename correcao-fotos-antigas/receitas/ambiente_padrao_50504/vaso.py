# remove o vaso e os galhos do centro da mesa (sala 50504), sem IA: tudo atras e feito de faixas horizontais
import cv2,numpy as np,glob
def ler(p): return cv2.imdecode(np.fromfile(p,np.uint8),1)
d=glob.glob('W:/2026/Corre*/_site/Marisa/50504*')[0].replace(chr(92),'/')
a=ler(d+'/_novas/Grafite_sala_2k_ug7BVR_v3.png'); H,W=a.shape[:2]; A=a.astype(np.float32)
ox,oy=880,1180
def pts(l): return np.int32([[(ox+x/4)*8,(oy+y/4)*8] for x,y in l])
vaso=[(405,600),(595,600),(598,790),(635,880),(645,925),(620,960),(790,960),(720,885),(680,840),(680,800),(695,740),(690,695),(825,695),(830,765),(885,820),(950,900),(972,985),(962,1070),(915,1160),(850,1245),(800,1275),(505,1275),(440,1210),(370,1105),(338,1010),(342,945),(385,865),(398,825),(394,720)]
miolo=[(520,880),(630,780),(710,780),(740,880),(820,880),(850,1150),(500,1150)]
galhos=[(555,100),(600,92),(690,200),(745,135),(780,170),(845,200),(955,100),(1050,70),(1052,130),(960,250),(905,350),(965,330),(1040,355),(1030,395),(930,470),(860,570),(815,712),(715,712),(690,560),(665,460),(570,365),(575,325),(640,350),(655,300),(600,200)]
sombra=[(760,1178),(1180,1180),(1440,1188),(1530,1205),(1530,1262),(1380,1285),(1150,1295),(760,1282)]
M=np.zeros((H*8//1,W*8//1),np.uint8) if False else None
big=np.zeros((600*8,600*8),np.uint8); off=np.array([(ox-120)*8,(oy-60)*8])
for p in (vaso,miolo,galhos,sombra): cv2.fillPoly(big,[pts(p)-off],255,cv2.LINE_AA)
sm=cv2.resize(big,(600,600),interpolation=cv2.INTER_AREA)
sm=cv2.dilate((sm>20).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))
m=np.zeros((H,W),np.uint8); m[oy-60:oy+540,ox-120:ox+480]=sm
# borda de tras do tampo (parabola ajustada fora do vaso)
ex=np.array([0,200,340,960,1200,1400]); ey=np.array([1078,1052,1042,1048,1078,1122])
c=np.polyfit(ox+ex/4,oy+ey/4,4)
X=np.arange(W,dtype=np.float32); borda=np.polyval(c,np.clip(X,ox,ox+372)).astype(np.float32)
# refina a borda com o contorno real (maior salto de claro para baixo) nas colunas livres do vaso
gy=cv2.Sobel(cv2.GaussianBlur(cv2.cvtColor(a,cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),0.7),cv2.CV_32F,0,1)
bx,by=[],[]
for x in range(ox-40,ox+385):
    if m[1420:1470,x].any(): continue
    y1=int(np.polyval(c,np.clip(x,ox,ox+372))); j=y1-7+int(np.argmax(gy[y1-7:y1+8,x]))
    p=gy[j-1:j+2,x]; den=p[0]-2*p[1]+p[2]; bx.append(x); by.append(j+(0.5*(p[0]-p[2])/den if den else 0))
bx,by=np.array(bx),np.array(by); w_=np.ones(len(bx))
for it in range(8):
    c=np.polyfit(bx,by,4,w=w_); w_=1/np.maximum(1,np.abs(by-np.polyval(c,bx)))
print('borda: colunas',len(bx),'erro mediano',round(float(np.median(np.abs(by-np.polyval(c,bx)))),2))
borda=np.polyval(c,np.clip(X,bx.min(),bx.max())).astype(np.float32)
y0=float(np.polyval(c,ox+160))
dy=borda-y0
Yg,Xg=np.mgrid[0:H,0:W].astype(np.float32)
def remap(img,s,inter=cv2.INTER_CUBIC): return cv2.remap(img,Xg,Yg+s*dy[None,:],inter,borderMode=cv2.BORDER_REPLICATE)
def por_linha(img,m,larg=105,sig=6,so_esq=False):
    # tom: interpola linha a linha entre as bordas limpas; textura: faixas limpas dos lados, espelhadas
    bl=cv2.GaussianBlur(img,(0,0),sig,sigmaY=0.7)
    res=img.copy()
    cols=np.where(m.any(0))[0]; A0,A1=cols.min(),cols.max()+1
    tri=lambda u:(larg-1)-np.abs((u%(2*larg-2))-(larg-1))
    for y in np.where(m.any(1))[0]:
        xs=np.where(m[y])[0]
        x0,x1=xs.min(),xs.max()+1
        L=img[y,x0-20:x0-3].mean(0); R=img[y,x1+3:x1+20].mean(0)
        x=np.arange(x0,x1); t=((x-x0+.5)/(x1-x0))[:,None]
        low=L*(1-t)+R*t
        xl=A0-6-tri(x-A0); xr=xl if so_esq else A1+6+tri(A1-1-x)
        s=np.zeros_like(t) if so_esq else np.clip((x-A0)/(A1-A0),0,1)[:,None]
        s=s*s*(3-2*s)
        tx=((img[y,xl]-bl[y,xl])*(1-s)+(img[y,xr]-bl[y,xr])*s)/np.sqrt((1-s)**2+s**2)
        k=m[y,x0:x1]>0
        res[y,x0:x1][k]=(low+tx)[k]
    return res
res=A.copy()
# 1) sofa e trilho (acima do piso)
yp=oy+int(932/4)
msofa=m.copy(); msofa[yp:]=0
r1=por_linha(A,msofa); res[msofa>0]=r1[msofa>0]
# 2) piso entre o trilho e o tampo: copia deslocada do proprio piso
abaixo=(Yg>=borda[None,:]+0.8)
mpiso=(m>0)&(Yg>=yp)&~abaixo
rf=por_linha(A,mpiso.astype(np.uint8),110,9)
res[mpiso]=rf[mpiso]
# 3) tampo: tom = superficie suave ajustada so no marmore limpo; veios = faixa limpa da esquerda, espelhada
dentro=(Yg>=borda[None,:]+0.8)
claro=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)>165
area=np.zeros_like(m,bool); area[1425:1505,830:1262]=True
limpo=area&claro&(Yg>=borda[None,:]+5)&(cv2.dilate(m,np.ones((9,9),np.uint8))==0)
yy,xx=np.nonzero(limpo); u=(xx-1050)/200.; v=Yg[yy,xx]-borda[xx]; v=v/60.
base=lambda u,v:np.stack([np.ones_like(u),u,v,u*u,u*v,v*v,u**3,v**3,u*u*v,u*v*v],1)
B=base(u,v); mt=(m>0)&dentro
ty,tx_=np.nonzero(mt); T=base((tx_-1050)/200.,(Yg[ty,tx_]-borda[tx_])/60.)
bl=cv2.GaussianBlur(A,(0,0),7,sigmaY=0.8)
cols=np.where(mt.any(0))[0]; A0=cols.min(); larg=int(min(110,A0-6-835))
tri=(larg-1)-np.abs(((tx_-A0)%(2*larg-2))-(larg-1)); xs_=A0-6-tri
yfonte=np.clip(np.rint(ty-borda[tx_]+borda[xs_]),0,H-1).astype(int)
for k in range(3):
    z=A[yy,xx,k]; w_=np.ones_like(z)
    for it in range(6):
        coef=np.linalg.lstsq(B*w_[:,None],z*w_,rcond=None)[0]; r_=z-B@coef; w_=1/np.maximum(1,np.abs(r_)/3)
    veio=np.clip(A[yfonte,xs_,k]-bl[yfonte,xs_,k],-14,10)
    res[ty,tx_,k]=T@coef+veio
print('pixels limpos',len(yy),'larg textura',larg)
# quina de tras: redesenhada com antisserrilhado, piso em cima e marmore embaixo
colm=np.where((cv2.dilate(m,np.ones((5,5),np.uint8))>0)&(np.abs(Yg-borda[None,:])<6))
cima=np.rint(borda-4).astype(int); baixo=np.rint(borda+4).astype(int); xi=np.arange(W)
fp=res[np.clip(cima,0,H-1),xi]; mb=res[np.clip(baixo,0,H-1),xi]
for y,x in zip(*colm):
    d_=y-borda[x]
    if abs(d_)<=3.5:
        al=float(np.clip(d_+0.5,0,1)); res[y,x]=fp[x]*(1-al)+mb[x]*al; m[y,x]=1
res=np.clip(res,0,255)
w=np.clip(cv2.GaussianBlur(m.astype(np.float32),(0,0),1.0),0,1)[...,None]
w=np.where(m[...,None]>0,1.0,w*0)
out=(A*(1-w)+res*w+.5).astype(np.uint8)
cv2.imencode('.png',out)[1].tofile('sala_sem_vaso.png')
cv2.imwrite('sala_sem_vaso.jpg',out,[1,94])
cv2.imwrite('vaso_zoom_depois.png',cv2.resize(out[1180:1540,880:1240],None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC))
print('alterados',int((m>0).sum()))
