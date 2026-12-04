# costas v2: a IA criou 2 barras no contorno (esquerda-frente e tras-direita). Apaga as duas e refaz as curvas; gratis
import os,sys,numpy as np,cv2
from PIL import Image
f=open('saida_costas45v2.txt',encoding='utf-8').read().strip(); src=np.array(Image.open(f).convert('RGB'),np.float32)
H,W=src.shape[:2]; K=1.024
def P(p): return np.float32([(x*K,y*K+1024) for x,y in p])
def mask(polys,sig=0.8):
    m=np.zeros((H*2,W*2),np.uint8)
    for p in polys: cv2.fillPoly(m,[np.int32(P(p)*2)],255)
    m=cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    return cv2.GaussianBlur(m,(0,0),sig)
apagar=[
 # barra esquerda-frente + curva antiga da perna esquerda
 [(215,466),(262,466),(268,505),(285,524),(330,545),(327,527),(300,522),(330,548),(480,626),(700,742),(820,806),(846,790),(846,815),(862,830),(858,872),(820,880),(760,868),(640,806),(480,718),(330,636),(235,590),(205,545),(210,505)],
 # barra tras-direita (ate encostar na barra horizontal) + curva antiga de tras
 [(1052,326),(1096,322),(1106,338),(1130,352),(1250,396),(1450,468),(1600,522),(1715,566),(1640,566),(1500,558),(1500,545),(1380,500),(1250,452),(1120,396),(1092,372),(1105,386),(1086,392),(1070,380),(1048,350)],
 # curva antiga da perna da frente
 [(838,772),(884,772),(886,800),(905,790),(900,830),(880,865),(840,872),(815,850),(830,815)],
]
# barras que ficam (nunca apagar)
manter=[[(330,527),(500,531),(900,545),(1400,558),(1715,569),(1715,602),(1400,592),(900,576),(500,562),(330,558)]]
lab=cv2.cvtColor(src/255,cv2.COLOR_RGB2LAB)
M=mask(apagar,1.0); K_=mask(manter,0.7); M=M*(1-K_)
ouro=cv2.dilate((lab[...,2]>15).astype(np.uint8),np.ones((9,9),np.uint8))
val=((M<0.02)&(ouro==0)).astype(np.float32)
def conv(s): return cv2.GaussianBlur(src*val[...,None],(0,0),s), cv2.GaussianBlur(val,(0,0),s)
(a,wa),(b,wb),(c,wc)=conv(7),conv(18),conv(45)
t=np.clip(wa/0.25,0,1)[...,None]; u=np.clip(wb/0.2,0,1)[...,None]
fundo=a/np.maximum(wa,1e-4)[...,None]*t+(1-t)*(b/np.maximum(wb,1e-4)[...,None]*u+(1-u)*c/np.maximum(wc,1e-4)[...,None])
fundo+=np.random.default_rng(3).normal(0,1.2,(H,W,1))
# piso: modelo suave (polinomio) ajustado no piso limpo; cobre tambem as sombras das barras apagadas
Md=cv2.dilate((M>0.05).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(35,35))).astype(np.float32)
Md=np.clip(cv2.GaussianBlur(Md,(0,0),9),0,1)*(1-K_)
yy,xx=np.mgrid[0:H,0:W]
long_=cv2.dilate((lab[...,2]>13).astype(np.uint8),np.ones((41,41),np.uint8))
amo=(Md<0.02)&(long_==0)&(yy>int(1024+190*K))&(lab[...,0]>70)
amo&=(yy%4==0)&(xx%4==0)
def termos(x,y): x=x/W*2-1; y=(y-1536)/512; return np.stack([x**i*y**j for i in range(6) for j in range(6-i)],-1)
A=termos(xx[amo].astype(np.float64),yy[amo].astype(np.float64)); v=src[amo].astype(np.float64); p=np.ones(len(v))
for _ in range(6):
    C=np.linalg.lstsq(A*p[:,None],v*p[:,None],rcond=None)[0]; r=np.abs(A@C-v).mean(1); p=1/np.maximum(r,1.5)**0.5
reg=(Md>0)
piso=fundo.copy(); piso[reg]=termos(xx[reg].astype(np.float64),yy[reg].astype(np.float64))@C+np.random.default_rng(3).normal(0,1.2,(reg.sum(),1))
g=np.clip((yy-(1024+200*K))/40,0,1)[...,None]   # perto do estofado usa o preenchimento local
fundo=piso*g+fundo*(1-g)
Md=np.maximum(M,Md*g[...,0]*(1-(cv2.dilate((lab[...,2]>15).astype(np.uint8),np.ones((5,5),np.uint8))*(M<0.02))))
Md=Md*((cv2.dilate((lab[...,0]<80).astype(np.uint8),np.ones((3,3),np.uint8))==0)|(yy>1024+200*K)|(M>0.02))
out=src*(1-Md[...,None])+fundo*Md[...,None]
# curvas novas: tubo varrido numa bezier, com o perfil de cor amostrado nas duas pontas
def perfil(p,d,w,n=64):
    d=d/np.linalg.norm(d); nv=np.float32([-d[1],d[0]]); s=np.linspace(-.5,.5,n)*w
    pts=p+nv*s[:,None]
    acc=0
    for k in (-3,0,3):
        q=(pts+d*k).astype(np.float32)
        acc=acc+cv2.remap(src,q[:,0][None],q[:,1][None],cv2.INTER_LINEAR)[0]
    return acc/3
def tubo(img,p0,c1,c2,p3,w0,w1):
    p0,c1,c2,p3=P([p0,c1,c2,p3]); w0*=K; w1*=K
    a=perfil(p0,c1-p0,w0); b=perfil(p3,p3-c2,w1); n=len(a)
    acc=np.zeros((H,W,3),np.float32); peso=np.zeros((H,W),np.float32)
    S=3; cov=np.zeros((H*S,W*S),np.uint8); N=500; dist=np.full((H,W),1e9,np.float32)
    for i,t in enumerate(np.linspace(0,1,N)):
        q=(1-t)**3*p0+3*(1-t)**2*t*c1+3*(1-t)*t*t*c2+t**3*p3
        d=3*(1-t)**2*(c1-p0)+6*(1-t)*t*(c2-c1)+3*t*t*(p3-c2); d=d/np.linalg.norm(d); nv=np.float32([-d[1],d[0]])
        w=w0+(w1-w0)*t; col=a*(1-t)+b*t
        cv2.circle(cov,tuple(np.int32(q*S)),int(w/2*S-0.5),255,-1)
        x0,y0=np.int32(q-w)-1; x1,y1=np.int32(q+w)+2
        yy,xx=np.mgrid[y0:y1,x0:x1]; rx=xx-q[0]; ry=yy-q[1]
        al=np.abs(rx*d[0]+ry*d[1]); s=rx*nv[0]+ry*nv[1]; r=np.hypot(rx,ry)
        sel=(r<dist[y0:y1,x0:x1])&(r<w)
        idx=np.clip((s/w+.5)*(n-1),0,n-1)
        lo=idx.astype(int); fr=(idx-lo)[...,None]; v=col[lo]*(1-fr)+col[np.minimum(lo+1,n-1)]*fr
        reg=acc[y0:y1,x0:x1]; reg[sel]=v[sel]; dist[y0:y1,x0:x1][sel]=r[sel]
    al=cv2.resize(cov,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    al=cv2.GaussianBlur(al,(0,0),0.6)
    # funde as pontas com o tubo existente
    yy,xx=np.mgrid[0:H,0:W]
    for e,d in ((p0,c1-p0),(p3,c2-p3)):
        d=d/np.linalg.norm(d); s=(xx-e[0])*d[0]+(yy-e[1])*d[1]; r=np.hypot(xx-e[0],yy-e[1])
        al=np.where(r<45,al*np.clip(s/9,0,1),al)
    # sombra leve sob a curva
    som=cv2.GaussianBlur(np.roll(al,(6,-3),(0,1)),(0,0),5)*0.16*(1-al)
    img=img*(1-som[...,None])
    return img*(1-al[...,None])+acc*al[...,None]
# esquerda: perna -> barra horizontal
out=tubo(out,(241.5,455),(243,525),(262,542),(345,543.5),30,31)
# tras: perna -> diagonal que vem para a frente
out=tubo(out,(1071,305),(1073,340),(1080,342),(1058,397),25,24)
# frente: perna -> diagonal que vai para tras
out=tubo(out,(862.5,752),(864,850),(874,860),(906,769),37,29)
d=f.replace('_v1.png','_v2.png'); Image.fromarray(np.clip(out+0.5,0,255).astype(np.uint8)).save(d)
im=Image.fromarray(np.clip(out+0.5,0,255).astype(np.uint8))
S_='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/e59702d1-136f-4096-baae-953b2a32fd85/scratchpad/'
im.crop((0,1024,2048,2048)).resize((2000,1000),Image.LANCZOS).save(S_+'lc.jpg',quality=95)

# retoques pontuais: sobras de 1-5 px nas emendas
o=np.array(im)
r=mask([[(1075,381),(1086,381),(1080,397),(1071,397)],[(1098,380),(1116,380),(1116,398),(1098,398)],
 [(222,455),(228.3,455),(228.3,470),(222,470)],
 [(1055,336),(1060.2,336),(1060.2,350),(1055,350)],[(1084.3,336),(1090,336),(1090,350),(1084.3,350)]],0.01)
o=cv2.inpaint(o,(r>0.2).astype(np.uint8)*255,3,cv2.INPAINT_TELEA)
# alisa a emenda serrilhada entre a perna da frente e a diagonal
a_=mask([[(878,758),(890,758),(883,800),(878,800)]],2.0)[...,None]
o=(o*(1-a_)+cv2.GaussianBlur(o,(0,0),1.6)*a_+0.5).astype(np.uint8)
im=Image.fromarray(o); im.save(d)
im.crop((0,1024,2048,2048)).resize((2000,1000),Image.LANCZOS).save(S_+'lc.jpg',quality=95)
im.save(S_+'60464_Bege_costas.jpg',quality=95); open('saida_costas_final.txt','w',encoding='utf-8').write(d)
# saliencias na emenda da barra esquerda: piso copiado da mesma coluna, ate a borda lisa da barra
o=np.array(im,np.float32); base_=o.copy()
def borda(x,xs,ys): return np.interp(x/K,xs,ys)*K+1024
for x in range(int(296*K),int(410*K)):
    f=np.clip(min(x-296*K,410*K-x)/8,0,1)
    for sinal,xs,ys in ((-1,[296,310,322,338,365,410],[505,517,522.5,525.6,526.9,528.0]),(1,[296,322,340,365,410],[556,556,556.2,558.0,559.4])):
        e=borda(x,xs,ys); h=int(24*K)
        ref=int(round(e+sinal*(h+2)))
        for k in range(0,h):
            y=int(np.floor(e))+sinal*k if sinal>0 else int(np.floor(e))-k
            cov=np.clip((y+0.5-e)*sinal+0.5,0,1)
            fy=np.clip((h-k)/8,0,1)
            novo=base_[min(ref+sinal*(k%6),H-1),x]
            a=cov*fy*f
            o[y,x]=o[y,x]*(1-a)+novo*a
im=Image.fromarray(np.clip(o+.5,0,255).astype(np.uint8)); im.save(d)
im.crop((0,1024,2048,2048)).resize((2000,1000),Image.LANCZOS).save(S_+'lc.jpg',quality=95); im.save(S_+'60464_Bege_costas.jpg',quality=95)
