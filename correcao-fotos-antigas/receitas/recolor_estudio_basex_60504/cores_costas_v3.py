# Leva a base corrigida do Bege (v3) as costas das outras 6 cores. Local, sem credito; so grava no scratchpad.
import glob,numpy as np,cv2
from PIL import Image,ImageDraw
O='C:/Users/USER/AppData/Local/Temp/claude/24e6ce73db33f066/58790aa4-2b5c-4086-ac1d-2a88d482fac1/scratchpad/fix/'
D=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/60464 *')[0]+'/_novas/'
R='C:/Users/USER/Desktop/Projeto/Kit-Ferramenta-Marketing-Drossi/correcao-fotos-antigas/receitas/recolor_estudio_basex_60504/'
ler=lambda p:np.array(Image.open(p).convert('RGB'),np.float32)
v2=ler(D+'Bege_costas45v2_2k_LiGokw_v2.png');v3=ler(D+'Bege_costas45v2_2k_LiGokw_v3.png');H,W=v2.shape[:2]
m=np.array(Image.open(R+'m_costas45_suave.png').convert('L'),np.float32)/255
if m.shape!=(H,W): m=cv2.resize(m,(W,H),interpolation=cv2.INTER_CUBIC)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
# borda de baixo do tecido nas 3 zonas retocadas (mesmas curvas usadas no Bege)
tec=[(1640,1172.5),(1660,1169),(1690,1163.3),(1742,1154.8),(1752,1155.3),(1762,1156.7),(1780,1153.7),(1801,1149.3),(1818,1145.2),(1833,1141.4)]
te=[(214,1088.3),(225,1091.4),(240,1097.4),(255,1103.2),(272,1110.2),(290,1117.6)]
def bm(x,y0,y1):   # borda de baixo da mascara original na coluna x
    c=m[y0:y1,x];k=np.nonzero(c>=.5)[0].max();return y0+k+.5+(c[k]-.5)/max(c[k]-c[k+1],1e-3)
la=[(896,bm(896,1300,1360)),(924,bm(924,1300,1360))]
for t,y0,y1 in ((tec,1120,1190),(te,1060,1130)):
    t[0]=(t[0][0],bm(t[0][0],y0,y1));t[-1]=(t[-1][0],bm(t[-1][0],y0,y1))
print(la,tec[0],tec[-1],te[0],te[-1])
Z=np.zeros((H,W),np.float32);A=m.copy()
for t in (tec,te,la):
    xs,ys=map(np.array,zip(*t))
    e=np.interp(xx,xs,ys)
    a=np.clip(e-yy-.2,-.9,.9)/1.8+.5                     # 1 = tecido, borda antisserrilhada
    f=np.clip(np.minimum(xx-xs[0],xs[-1]-xx)/4,0,1)       # entra/sai suave nas pontas
    z=f*np.clip((14-np.abs(yy-e))/4,0,1)
    A=A*(1-z)+a*z;Z=np.maximum(Z,z)
# fundo/perna sem tecido: abaixo da borda vem do Bege corrigido, estendido para cima dentro da faixa da borda
def estende(img,peso,s=2.2):
    p=peso.astype(np.float32);n=cv2.GaussianBlur(img*p[...,None],(0,0),s);d=cv2.GaussianBlur(p,(0,0),s)
    r=n/np.maximum(d,1e-4)[...,None];return np.where((p>.5)[...,None],img,np.where((d>1e-3)[...,None],r,img))
edge=np.full((H,W),-1e9,np.float32)
for t in (tec,te,la):
    xs,ys=map(np.array,zip(*t));k=(xx>=xs[0])&(xx<=xs[-1]);edge=np.where(k,np.interp(xx,xs,ys),edge)
zona=Z>0
baixo=estende(v3,zona&(yy>edge+1.6)|((~zona)&(m<.01)))
dif=np.abs(v3-v2).max(2)>6
dif=cv2.dilate(dif.astype(np.uint8),np.ones((5,5),np.uint8)).astype(np.float32)
dif=cv2.GaussianBlur(dif,(0,0),1.2)
fora=dif*(1-np.clip(cv2.GaussianBlur((m>.02).astype(np.float32),(0,0),1),0,1)*((Z<=0)|(yy<edge+3)))   # nunca mexe no tecido fora das zonas
cores=['Azul-Marinho','Cinza','Grafite','Marrom','Marrom-Rato','Preto']
for c in cores:
    r=ler(D+c+'_costas45_recolor_rcmx4n_v2.jpg')
    cor=estende(r,((m>.985)&(yy<edge-2.2)&zona)|((~zona)&(m>.985)),2.4)
    cor=cor+np.where((zona&(yy>=edge-2.2))[...,None],np.random.default_rng(2).normal(0,1.0,(H,W,1)),0)
    base=r*(1-fora[...,None])+v3*fora[...,None]
    comp=cor*A[...,None]+baixo*(1-A[...,None])
    z=Z[...,None];o=base*(1-z)+comp*z
    Image.fromarray(np.clip(o+.5,0,255).astype(np.uint8)).save(O+c+'_costas45_v3.jpg',quality=96,subsampling=0)
    d=np.abs(o-r).max(2);t=(m>.99)&(Z==0)
    print(c,'tecido alterado fora das zonas (max):',float(d[t].max()))
# folhas
P=lambda c:Image.open(O+c+'_costas45_v3.jpg').convert('RGB')
im=Image.new('RGB',(6*400,4*400+60),'white');dr=ImageDraw.Draw(im)
for k,c in enumerate(cores):
    a=P(c)
    for j,bx in enumerate([None,(1660,1080,1860,1280),(180,1040,380,1240),(800,1260,1160,1620)]):
        x=a.crop(bx) if bx else a;im.paste(x.resize((395,395),Image.LANCZOS),(k*400,j*400+20));
    dr.text((k*400+5,4),c,fill='black')
im.save(O+'cores_zoom.png')
im=Image.new('RGB',(1800,1640),'white');dr=ImageDraw.Draw(im)
for k,c in enumerate(['Azul-Marinho','Cinza','Marrom-Rato','Preto']):
    a=P(c)
    for j,bx in enumerate([(1790,1105,1860,1175),(200,1065,310,1140),(850,1300,950,1370),(1650,1120,1800,1190)]):
        x=a.crop(bx);r=min(445/x.width,400/x.height);im.paste(x.resize((int(x.width*r),int(x.height*r)),Image.LANCZOS),(k*450,j*405+20))
    dr.text((k*450+5,4),c,fill='black')
im.save(O+'cores_zoom2.png')

# folhas para aprovar: corrigida em cima, 37010 aprovada embaixo; ampliacoes
import json
E=json.load(open(R+'../../data/estado.json',encoding='utf-8'))
B=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/37010 *')[0]+'/'
ref={i['cor']:B+i['rel'] for i in E['marisa-4']['final']['itens'] if i['tipo']=='costas45'}
todas=['Bege']+cores;Sx=420
def foto(c): return Image.fromarray(np.uint8(v3)) if c=='Bege' else P(c)
im=Image.new('RGB',(7*Sx,2*Sx+40),'white');dr=ImageDraw.Draw(im)
z=Image.new('RGB',(7*Sx,3*Sx+20),'white');dz=ImageDraw.Draw(z)
for k,c in enumerate(todas):
    a=foto(c);n=c.replace('-',' ');im.paste(a.resize((Sx,Sx),Image.LANCZOS),(k*Sx,20));dr.text((k*Sx+6,4),n+' - 60464 corrigida',fill='black')
    r=Image.open(ref[n]).convert('RGB');im.paste(r.resize((Sx,Sx),Image.LANCZOS),(k*Sx,Sx+40));dr.text((k*Sx+6,Sx+24),n+' - 37010 aprovada',fill='black')
    L=[np.median(cv2.cvtColor(np.float32(q.resize((1024,1024)))/255,cv2.COLOR_RGB2LAB)[250:600,380:680].reshape(-1,3),0) for q in (a,r)]
    print(n,np.round(L[0],1),np.round(L[1],1),'dif',np.round(np.abs(L[0]-L[1]).max(),1))
    for j,bx in enumerate([(1650,1060,1880,1290),(180,1030,410,1260),(800,1270,1180,1650)]): z.paste(a.crop(bx).resize((Sx-4,Sx-4),Image.LANCZOS),(k*Sx,j*Sx+20))
    dz.text((k*Sx+6,4),n,fill='black')
im.save(O+'60464_cores_costas45_v3.jpg',quality=93);z.save(O+'60464_bordas_costas45_v3.jpg',quality=94)
