# Tira a lasca do alto da perna da frente nas 7 frentes da 60464 (e o pontinho bege / dente da mascara nas cores). Local, sem credito.
import glob,numpy as np,cv2
from PIL import Image,ImageDraw
O='C:/Users/USER/AppData/Local/Temp/claude/24e6ce73db33f066/58790aa4-2b5c-4086-ac1d-2a88d482fac1/scratchpad/fix/'
D=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/60464 *')[0]+'/_novas/'
R='C:/Users/USER/Desktop/Projeto/Kit-Ferramenta-Marketing-Drossi/correcao-fotos-antigas/receitas/recolor_estudio_basex_60504/'
ler=lambda p:np.array(Image.open(p).convert('RGB'),np.float32)
src=ler(D+'Bege_frente45_2k_WmElXz_v2.png');H,W=src.shape[:2]
def poly(pts,sig=.6,S=8):
    pts=np.float32(pts);x0,y0=np.int32(pts.min(0))-6;x1,y1=np.int32(pts.max(0))+7
    m=np.zeros(((y1-y0)*S,(x1-x0)*S),np.uint8);cv2.fillPoly(m,[np.int32((pts-[x0,y0])*S)],255)
    m=cv2.resize(m,(int(x1-x0),int(y1-y0)),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    M=np.zeros((H,W),np.float32);M[y0:y1,x0:x1]=cv2.GaussianBlur(m,(0,0),sig);return M
def bl(a,b,m): return a*(1-m[...,None])+b*m[...,None]
# ---- Bege ----
fundo=np.roll(src,(6,22),(0,1))                 # fundo logo a esquerda, um pouco acima
out=bl(src,np.roll(src,(-16,14),(0,1)),poly([(1295,1443.2),(1303,1445.2),(1311.5,1447.4),(1311.5,1466),(1303,1466),(1293,1452)]))
perna=np.roll(np.roll(src,-26,0),1,1)           # perna 26 px abaixo (inclina 1 px)
mp=poly([(1303,1445.3),(1311,1447.3),(1318,1449.2),(1318,1472),(1303,1472)],.6)
out=bl(out,perna,mp*np.clip((1470-np.arange(H))/8,0,1)[:,None]*np.clip((1318-np.arange(W))/5,0,1)[None])
Image.fromarray(np.clip(out+.5,0,255).astype(np.uint8)).save(O+'Bege_frente45_v3.png')
v3=out
# ---- cores ----
m=np.array(Image.open(R+'m_frente45_suave.png').convert('L'),np.float32)/255
if m.shape!=(H,W): m=cv2.resize(m,(W,H),interpolation=cv2.INTER_CUBIC)
def bm(x,y0=1400,y1=1470):
    c=m[y0:y1,x];k=np.nonzero(c>=.5)[0].max();return y0+k+.5+(c[k]-.5)/max(c[k]-c[k+1],1e-3)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
t=[(1284,bm(1284)),(1298,1444.9),(1312,1447.8),(1325,1450.3),(1334,1451.5),(1342,1451.3),(1352,bm(1352))]
print('borda',[(x,round(float(y),1)) for x,y in t],[round(float(bm(x)),1) for x in (1298,1312,1325,1334,1342)])
xs,ys=map(np.array,zip(*t))
fx=np.interp(np.arange(W),xs,ys);fx=cv2.GaussianBlur(fx[None].astype(np.float32),(0,0),1.5)[0]
edge=np.where((xx>=xs[0])&(xx<=xs[-1]),fx[None],-1e9)
f=np.clip(np.minimum(xx-xs[0],xs[-1]-xx)/4,0,1);Z=f*np.clip((16-np.abs(yy-edge))/4,0,1);zona=Z>0
A=m*(1-Z)+(np.clip(edge-yy-.2,-.9,.9)/1.8+.5)*Z
def estende(img,p,s):
    p=p.astype(np.float32);n=cv2.GaussianBlur(img*p[...,None],(0,0),s);d=cv2.GaussianBlur(p,(0,0),s)
    r=n/np.maximum(d,1e-4)[...,None];return np.where((p>.5)[...,None],img,np.where((d>1e-3)[...,None],r,img))
# sob o tecido: a perna continua para cima (linhas de baixo), sem a ponta do tecido Bege
b2=v3.copy();dentro=(xx>1311)&(xx<1346)&(yy>1438)&(yy<1462)
pn=np.roll(np.roll(v3,-28,0),1,1);k=np.clip((1462-yy)/5,0,1)*dentro
b2=bl(b2,pn,k)
pr=poly([(1304,1436),(1349.2,1436),(1348.6,1462),(1304,1462)],.5)*np.clip((1462-yy)/5,0,1)*((xx>1303)&(xx<1356))
b2=bl(b2,pn,pr)
baixo=estende(b2,zona&((yy>edge+1.6)|((xx>1311)&(xx<1347)))|((~zona)&(m<.01)),2.2)
dif=cv2.GaussianBlur(cv2.dilate((np.abs(v3-src).max(2)>4).astype(np.uint8),np.ones((5,5),np.uint8)).astype(np.float32),(0,0),1.2)
fora=dif*(1-cv2.GaussianBlur((m>.02).astype(np.float32),(0,0),1))*(~zona)
nomes=['Azul-Marinho','Cinza','Grafite','Marrom','Marrom-Rato','Preto']
for c in nomes:
    r=ler(D+c+'_frente45_recolor_rcmx4n_v2.jpg')
    cor=estende(r,((m>.985)&(yy<edge-3)&zona)|((~zona)&(m>.985)),2.6)
    base=r*(1-fora[...,None])+v3*fora[...,None]
    comp=cor*A[...,None]+baixo*(1-A[...,None])
    o=base*(1-Z[...,None])+comp*Z[...,None]
    Image.fromarray(np.clip(o+.5,0,255).astype(np.uint8)).save(O+c+'_frente45_v3.jpg',quality=96,subsampling=0)
    d=np.abs(o-r).max(2);print(c,'mudou',round(float((d>8).mean()*100),3),'%',' caixa',[int(v) for v in (np.nonzero(d>8)[1].min(),np.nonzero(d>8)[1].max(),np.nonzero(d>8)[0].min(),np.nonzero(d>8)[0].max())])
todas=['Bege']+nomes
P=lambda c:Image.open(O+c+('_frente45_v3.png' if c=='Bege' else '_frente45_v3.jpg')).convert('RGB')
im=Image.new('RGB',(7*420,3*440),'white');d=ImageDraw.Draw(im)
for k,c in enumerate(todas):
    a=P(c);v=Image.open(D+('Bege_frente45_2k_WmElXz_v2.png' if c=='Bege' else c+'_frente45_recolor_rcmx4n_v2.jpg')).convert('RGB')
    bx=(1280,1420,1380,1520)
    for j,x in enumerate((v.crop(bx),a.crop(bx),a)): im.paste(x.resize((415,415),Image.LANCZOS),(k*420,j*440+20))
    d.text((k*420+4,4),c+' ANTES',fill='black');d.text((k*420+4,444),c+' CORRIGIDA',fill='black')
im.save(O+'60464_frentes_v3.png')
# ponto claro apontado pela outra sessao (encosto x braco direito)
z=Image.new('RGB',(1660,830));
for k,c in enumerate(('Preto','Azul-Marinho')): z.paste(P(c).crop((1480,560,1780,860)).resize((820,820),Image.LANCZOS),(k*830,0))
z.save(O+'ponto.png')
