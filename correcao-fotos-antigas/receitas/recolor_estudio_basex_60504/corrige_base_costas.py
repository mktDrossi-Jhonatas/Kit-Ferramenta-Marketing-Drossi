# Costas Bege 60464: tira tocos/lasca e refaz a diagonal inteira do X com um tubo continuo. Local, sem credito.
import glob,numpy as np,cv2
from PIL import Image
O='C:/Users/USER/AppData/Local/Temp/claude/24e6ce73db33f066/58790aa4-2b5c-4086-ac1d-2a88d482fac1/scratchpad/fix/'
f=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/60464 *')[0]+'/_novas/Bege_costas45v2_2k_LiGokw_v2.png'
src=np.array(Image.open(f).convert('RGB'),np.float32); H,W=src.shape[:2]; out=src.copy()
rng=np.random.default_rng(5)
def poly(pts,sig=.6,S=8):
    pts=np.float32(pts);x0,y0=np.int32(pts.min(0))-6;x1,y1=np.int32(pts.max(0))+7
    m=np.zeros(((y1-y0)*S,(x1-x0)*S),np.uint8);cv2.fillPoly(m,[np.int32((pts-[x0,y0])*S)],255)
    m=cv2.resize(m,(int(x1-x0),int(y1-y0)),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    M=np.zeros((H,W),np.float32);M[y0:y1,x0:x1]=cv2.GaussianBlur(m,(0,0),sig);return M
def bl(a,b,m): return a*(1-m[...,None])+b*m[...,None]
def grao(shape,s=.9): return cv2.GaussianBlur(rng.normal(0,s*2,shape).astype(np.float32),(0,0),.7)
def fundo_de(y0,y1,x0,x1):
    v=src[y0:y1,x0:x1].mean((0,1));return v+grao((H,W))[...,None]
# ---------- tocos ----------
tec=[(1640,1172.5),(1660,1169),(1690,1163.8),(1742,1155.3),(1752,1156.6),(1762,1158),(1780,1155),(1800,1151),(1818,1146.2),(1833,1142)]
bg=fundo_de(1172,1184,1700,1790)
out=bl(out,bg,poly([(x,y-(.5 if x<1745 else 1.3)) for x,y in tec[1:8]]+[(1803,1151),(1803,1176),(1795,1178),(1670,1178)]))
leg=np.roll(np.roll(src,-44,0),1,1)
mleg=poly([(1801.3,1149.3),(1818,1145.2),(1832.5,1141.2),(1840,1141),(1840,1186),(1796,1186),(1796,1152.2)],.6)
ram=np.clip((1184-np.arange(H))/10,0,1)[:,None]
out=bl(out,leg,mleg*ram)
te=[(214,1088.5),(225,1092.2),(240,1098.2),(255,1104.4),(272,1111),(290,1117.6)]
bg=fundo_de(1120,1132,262,300)
out=bl(out,bg,poly([(246,1099.2)]+[(x,y-k) for (x,y),k in zip(te[3:],(1.2,.8,0))]+[(290,1119),(280,1122),(262,1126),(243,1126)]))
leg=np.roll(np.roll(src,-34,0),-2,1)
mleg=poly([(x,y-.8) for x,y in te[:4]]+[(255,1138),(212,1138)],.6)
ram=np.clip((1136-np.arange(H))/10,0,1)[:,None]
lado=np.clip((np.arange(W)-224)/5,0,1)[None]
out=bl(out,leg,mleg*ram*lado)
for t,x0,x1 in ((te,212,252),(tec,1800,1836)):
    xs,ys=zip(*t)
    yy,xx=np.mgrid[0:H,x0:x1];d=yy-np.interp(xx,xs,ys)
    d=d+1;g=np.exp(-np.maximum(d,0)/6)*.22*np.clip((d+1)/2.5,0,1)
    ouro=np.clip((out[:,x0:x1,0]-out[:,x0:x1,2]-25)/30,0,1)
    out[:,x0:x1]*=(1-(g*ouro)[...,None])
bg=fundo_de(1344,1356,912,930)
out=bl(out,bg,poly([(899.6,1335.4),(906,1334.4),(914,1332.9),(917,1336),(902,1360),(899.6,1360)],.5))
# ---------- diagonal do X ----------
def linha(y): return np.interp(y,[1432,1598,1780],[1085.5,1011.5,932.5])
def larg(y): return np.interp(y,[1340,1432,1598,1780],[27,27.5,33,39])
base=out.copy()

from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
def cx(y):
    return 1096.5 if y<1335 else np.interp(y,[1335,1370,1432],[1096.5,1099,1085.5]) if y<1432 else linha(y)
# area a limpar: tubo antigo + halo + ponta antiga; fundo por membrana (sem emenda), metal que fica nao entra
Mz=np.zeros((H,W),bool)
for y in range(1334,1574): Mz[y,int(cx(y)-24):int(cx(y)+24)]=True
for y in range(1612,1800): Mz[y,int(linha(y)-larg(y)*.5-5):int(linha(y)+larg(y)*.55+10)]=True
for y in range(1796,1906): Mz[y,848:int(np.interp(y,[1796,1830,1880,1906],[964,960,945,925]))]=True
metal=np.zeros((H,W),bool)
ytop=lambda x:1573+(x-820)*.0265
yy,xx=np.mgrid[0:H,0:W]
metal|=(yy>ytop(xx)-3)&(yy<ytop(xx)+36)
metal|=(yy>1330)&(yy<1796)&(xx>859)&(xx<906)
metal|=(yy<1334)&(yy>1285)&(np.abs(xx-1096.5)<17)
Mz&=~metal
ids=-np.ones((H,W),int);ids[Mz]=np.arange(Mz.sum())
py,px=np.nonzero(Mz);diag=np.zeros(len(py));rhs=np.zeros((len(py),3));I=[];Jc=[]
sb=cv2.GaussianBlur(base,(0,0),2.0)
for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
    qy,qx=py+dy,px+dx;ok=~metal[qy,qx];diag+=ok
    dentro=ok&Mz[qy,qx];I.append(np.nonzero(dentro)[0]);Jc.append(ids[qy[dentro],qx[dentro]])
    fora=ok&~Mz[qy,qx];rhs[fora]+=sb[qy[fora],qx[fora]]
I=np.concatenate(I+[np.arange(len(py))]);v=np.r_[-np.ones(len(I)-len(py)),np.maximum(diag,1)];Jc=np.concatenate(Jc+[np.arange(len(py))])
L=coo_matrix((v,(I,Jc)),shape=(len(py),)*2).tocsc()
sol=np.stack([spsolve(L,rhs[:,k]) for k in range(3)],1)
fill=base.copy();fill[py,px]=sol+grao((H,W),1.3)[py,px][:,None]
pena=np.clip(cv2.GaussianBlur(Mz.astype(np.float32),(0,0),1.5)*2-.5,0,1)*(Mz)
out=bl(out,fill,np.maximum(pena,Mz*1.0*(pena>.4)))
for x in range(975,1062):
    t=(x-975)/87; acc=0
    for xa,w in ((968,1-t),(1066,t)):
        dy=(x-xa)*.025
        ys=(np.arange(1566,1620)-dy).astype(np.float32)
        col=cv2.remap(cv2.blur(base,(7,1)),np.full((1,54),xa,np.float32),ys[None],cv2.INTER_LINEAR)[0]
        acc=acc+col*w
    g=min(1,(x-974)/6,(1062-x)/6)
    yb=np.arange(1566,1620);gg=(g*np.clip(np.minimum(yb-(ytop(x)-1),ytop(x)+38-yb)/2,0,1))[:,None]
    out[1566:1620,x]=out[1566:1620,x]*(1-gg)+(acc+grao((1,54),1.)[0][:,None])*gg
out[1568:1577,1033:1047]=out[1568:1577,1049:1063]
def perf(y,x0,x1,n=40,h=14):
    xs=np.linspace(x0,x1,n,dtype=np.float32)
    return np.mean([cv2.remap(src,xs[None],np.full((1,n),yy,np.float32),cv2.INTER_LINEAR)[0] for yy in range(y-h,y+h)],0)
Pt=perf(1312,1084.3,1108.8)
Pf=perf(1740,866,900.5)[::-1]
bez=lambda p,n:np.array([(1-t)**3*p[0]+3*(1-t)**2*t*p[1]+3*(1-t)*t*t*p[2]+t**3*p[3] for t in np.linspace(0,1,n)])
V=lambda *a:np.array(a,float)
d=V(linha(1700)-linha(1500),200);d/=np.linalg.norm(d)
A0=V(1096.8,1312);A1=V(1096.9,1338);J=V(linha(1425),1425)
J=V(1085.5+7*.446,1425)
F0=V(linha(1778),1778);F1=V(883.0,1764)
cam=[np.linspace(A0,A1,60),bez([A1,A1+V(.2,48),J-d*44,J],160)[1:],np.array([V(linha(y) if y>1432 else 1085.5+(1432-y)*.446,y) for y in np.linspace(1425,1778,420)])[1:],
 bez([F0,F0+d*106,F1+V(2.6,148),F1],260)[1:]]
nd=sum(map(len,cam[:3]));C=np.vstack(cam)
for _ in range(60):
    K=C.copy();K[1:-1]=(C[:-2]+2*C[1:-1]+C[2:])/4;C=K
s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]
T=np.gradient(C,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]
N=np.stack([T[:,1],-T[:,0]],1)
n_=len(C)
wid=np.array([larg(p[1]) if i<nd else 39 for i,p in enumerate(C)]);wid[:60]=27.6
wid[nd:]=np.linspace(39,40.4,n_-nd)
wid=cv2.GaussianBlur(wid[None].astype(np.float32),(0,0),12,borderType=cv2.BORDER_REPLICATE)[0]
mix=np.interp(s,[0,s[60],s[nd-1],s[-1]],[0,.0,.75,1])
esc=np.interp(s,[0,s[60],s[200],s[nd-1],s[nd+120],s[-1]],[1,1,.86,.84,.92,1])
S=4;X0,Y0,X1,Y1=840,1280,1150,1920
img=np.zeros(((Y1-Y0)*S,(X1-X0)*S,3),np.float32);cov=np.zeros(img.shape[:2],np.uint8)
nb=40;off=np.linspace(-.5,.5,nb+1)
def q(p): return (p-np.array([X0,Y0]))*S
for i in range(n_-1):
    j=min(i+2,n_-1)
    col=(Pt*(1-mix[i])+Pf*mix[i])*esc[i]
    pa=C[i][None]+N[i][None]*off[:,None]*wid[i];pb=C[j][None]+N[j][None]*off[:,None]*wid[j]
    for b in range(nb):
        k=np.int32(np.round(q(np.array([pa[b],pa[b+1],pb[b+1],pb[b]]))*16))
        cv2.fillConvexPoly(img,k,tuple(map(float,col[b])),shift=4);cv2.fillConvexPoly(cov,k,255,shift=4)
dim=(X1-X0,Y1-Y0)
c=cv2.resize(cov,dim,interpolation=cv2.INTER_AREA).astype(np.float32)/255
pre=cv2.resize(img*(cov[...,None]/255.).astype(np.float32),dim,interpolation=cv2.INTER_AREA)/np.maximum(c,1e-3)[...,None]
pre=cv2.GaussianBlur(pre*c[...,None],(0,0),.7)/np.maximum(cv2.GaussianBlur(c,(0,0),.7),1e-3)[...,None]
a=cv2.GaussianBlur(c,(0,0),.65)
yy,xx=np.mgrid[Y0:Y1,X0:X1]
a=a*np.clip((yy-1313)/16,0,1)
frente=(xx<906)&(yy<1800)
a=np.where(frente,a*np.clip((yy-1766)/22,0,1),a)
pre+=grao(pre.shape[:2],1.6)[...,None]
R=out[Y0:Y1,X0:X1]
som=np.roll(a,(5,-4),(0,1));som=cv2.GaussianBlur(som,(0,0),5)*.13*(1-a)*np.clip((yy-1400)/60,0,1)
R=R*(1-som[...,None])
ct=cv2.GaussianBlur(a,(0,0),3.2)*(1-a)*np.clip(np.minimum(yy-(1574+(xx-820)*.0265),(1604+(xx-820)*.0265)-yy)/4,0,1)*.45
R=R*(1-ct[...,None])
out[Y0:Y1,X0:X1]=R*(1-a[...,None])+pre*a[...,None]
fr=poly([(862,1700),(902.2,1700),(903.0,1779),(903.0,1792),(863.5,1792)],.5)*np.clip((1790-np.arange(H))/24,0,1)[:,None]
out=bl(out,src,fr)
# halo claro na borda esquerda da perna da frente: some aos poucos
for y in range(1690,1810):
    k=np.clip((y-1690)/70,0,1);v=out[y-2:y+3,850:857].mean((0,1))
    m=np.clip((864.6-np.arange(857,867))/1.5,0,1)[:,None]*k
    out[y,857:867]=np.minimum(out[y,857:867],out[y,857:867]*(1-m)+v*m)
Image.fromarray(np.clip(out+.5,0,255).astype(np.uint8)).save(O+'Bege_costas_v3.png')
