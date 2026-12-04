# 90893 ambiente: 6 cores a partir do Whisky aprovado. Local.
import glob,sys,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
src=open('saida_Whisky.txt',encoding='utf8').read().strip()
base=np.array(Image.open(src).convert('RGB'),np.float32);H=base.shape[0]
lab=lambda x:cv2.cvtColor((x/255).astype(np.float32),cv2.COLOR_RGB2LAB)
tor=lambda l:np.clip(cv2.cvtColor(l.astype(np.float32),cv2.COLOR_LAB2RGB),0,1)*255
L=lab(base)
k=1.06
pol=(np.array([(369,800),(390,787),(700,773),(1045,761),(1085,778),(1112,850),(1122,878),(1300,885),(1458,896),(1478,915),(1479,1172),(1440,1182),(760,1303),(718,1322),(678,1318),(500,1288),(318,1255),(298,1238),(296,938),(299,930),(312,928),(366,931)],np.float32)*k).astype(np.int32)
P=np.zeros((H,H),np.uint8);cv2.fillPoly(P,[pol],1)
gc=np.full((H,H),cv2.GC_BGD,np.uint8)
gc[cv2.dilate(P,np.ones((17,17),np.uint8))>0]=cv2.GC_PR_BGD
gc[P>0]=cv2.GC_PR_FGD
gc[cv2.erode(P,np.ones((31,31),np.uint8))>0]=cv2.GC_FGD
bgr=cv2.cvtColor(base.astype(np.uint8),cv2.COLOR_RGB2BGR)
cv2.grabCut(bgr,gc,None,np.zeros((1,65)),np.zeros((1,65)),5,cv2.GC_INIT_WITH_MASK)
m=((gc==1)|(gc==3)).astype(np.uint8)
def liso(x,s):
    a=cv2.resize(x.astype(np.float32),(H*2,H*2),interpolation=cv2.INTER_LINEAR)
    a=(cv2.GaussianBlur(a,(0,0),s)>.5).astype(np.float32)
    return cv2.resize(a,(H,H),interpolation=cv2.INTER_AREA)
m=liso(m,3)
# topo do braco de tras: reta (o grabcut ondula contra a janela)
def reta(m):
    a=cv2.resize(m,(H*2,H*2),interpolation=cv2.INTER_LINEAR)
    ln=lambda x:929+(x-1185)*11/255
    cv2.fillPoly(a,[(np.array([(1190,ln(1190)-22),(1515,ln(1515)-22),(1515,ln(1515)),(1190,ln(1190))])*2).astype(np.int32)],0)
    cv2.fillPoly(a,[(np.array([(1190,ln(1190)),(1515,ln(1515)),(1515,ln(1515)+25),(1190,ln(1190)+25)])*2).astype(np.int32)],1)
    return cv2.resize(a,(H,H),interpolation=cv2.INTER_AREA)
m=reta(m)
ch=np.hypot(L[...,1],L[...,2])
f=((L[...,0]<32)&(ch<11)).astype(np.uint8)
f=cv2.morphologyEx(f,cv2.MORPH_OPEN,np.ones((3,3),np.uint8));f=cv2.morphologyEx(f,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
n,l,st,_=cv2.connectedComponentsWithStats(f);f=np.isin(l,[i for i in range(1,n) if st[i,4]>1500]).astype(np.uint8)
fr=liso(f,3)
# base desenhada ponto a ponto (o brilho e a sombra do ferro confundem o detector)
S4=4
def P4(pts): return (np.array(pts,np.float32)*S4).round().astype(np.int32)
y_t=lambda x:1163+(x-305)*(1218.5-1163)/(706-305)      # topo da barra lateral
y_r=lambda x:1389.3-0.1815*(x-800)                      # topo da travessa da frente
faixas=[[(320,y_t(320)-22),(700,y_t(700)-22),(700,y_t(700)),(320,y_t(320))],
        [(724,y_r(724)-14),(1546,y_r(1546)-14),(1546,y_r(1546)),(724,y_r(724))],
        [(331,1183),(345,1185),(345,1331),(331,1328)],
        [(333,1182.3),(689,1236.8),(689,1252),(333,1197)]]
barras=[[(305,1163),(308,1162),(707,1218),(716,1218),(718,1222),(718,1420),(690,1420),(690,1237),(331,1182),(331,1420),(306,1420)],
        [(716,y_r(716)),(1566,y_r(1566)),(1566,y_r(1566)+26),(716,y_r(716)+26)],
        [(1566,1097),(1569,1095),(1571,1098),(1572,1420),(1551,1420),(1551,1262),(1566,1250)]]
f4=cv2.resize(fr,(H*S4,H*S4),interpolation=cv2.INTER_LINEAR)
for q in faixas: cv2.fillPoly(f4,[P4(q)],0)
for q in barras: cv2.fillPoly(f4,[P4(q)],1)
fr=cv2.resize(f4,(H,H),interpolation=cv2.INTER_AREA)
fz=np.zeros((H*S4,H*S4),np.float32)
for q in faixas: cv2.fillPoly(fz,[P4(q)],1)
m=np.maximum(m,cv2.resize(fz,(H,H),interpolation=cv2.INTER_AREA))
m=cv2.GaussianBlur(m,(0,0),.6)*(1-fr)
Image.fromarray(np.uint8(m*255)).save('previas/masc.png')
E=cv2.erode((m>.95).astype(np.uint8),np.ones((9,9),np.uint8))>0
Q=[5,15,50,90,99]
qs=np.percentile(L[...,0][E],Q)
S='../base-alta_pu_90893/previas/'
st_=lambda c:lab(np.array(Image.open(S+f'{c}_frente45.jpg').convert('RGB'),np.float32))
ms=np.array(Image.open(S+'masc_frente45.png').convert('L'))
fs=np.array(Image.open(S+'ferro_frente45.png').convert('L'))
Es=cv2.erode(((ms>240)&(fs<10)).astype(np.uint8),np.ones((15,15),np.uint8))>0
qW=np.percentile(st_('Whisky')[...,0][Es],Q)
nuc=cv2.erode((m>.9).astype(np.uint8),np.ones((5,5),np.uint8)).astype(np.float32)
ext=lambda x:np.where(nuc[...,None]>0,x,cv2.GaussianBlur(x*nuc[...,None],(0,0),3)/np.maximum(cv2.GaussianBlur(nuc,(0,0),3),1e-3)[...,None])
for c in ['Bege','Camel','Nozes','Branco','Preto','Verde']:
    if c=='Nozes':
        Image.fromarray(base.astype(np.uint8)).save('previas/Nozes.jpg',quality=95,subsampling=0);continue
    R=st_(c)[Es];qr=np.percentile(R[:,0],Q);ab=np.median(R[:,1:],0)
    # a sala ilumina diferente do estudio: mesma relacao do Whisky entre os dois
    g=qs[2]/qW[2]
    if c in('Bege','Branco'): g=1.0 if c=='Bege' else .99
    q=np.clip(qr*g,0,97);q=np.maximum.accumulate(q)
    n_=L.copy();n_[...,0]=np.interp(L[...,0],np.r_[0,qs,100],np.r_[min(q[0]*.6,6),q,min(100,q[-1]+(100-qs[-1])*.6)])
    if c in('Bege','Branco','Camel'):
        # sombra nao pode virar mancha cinza em cor clara
        piso=q[2]*np.clip(L[...,0]/qs[2],.05,1)**.42
        n_[...,0]=np.where(L[...,0]<qs[2],piso,n_[...,0])
    if c=='Bege': ab=ab*1.45
    if c=='Branco': ab=ab+np.array([.3,1.8])
    rel=np.clip(n_[...,0]/max(q[2],8),.55,1.15)**.5
    n_[...,1]=ab[0]*rel+(L[...,1]-np.median(L[E][:,1]))*.15
    n_[...,2]=ab[1]*rel+(L[...,2]-np.median(L[E][:,2]))*.15
    o=base*(1-m[...,None])+ext(tor(n_))*m[...,None]
    Image.fromarray(np.uint8(o.clip(0,255)+.5)).save(f'previas/{c}.jpg',quality=95,subsampling=0)
Image.fromarray(base.astype(np.uint8)).save('previas/Whisky.jpg',quality=95,subsampling=0)
F=ImageFont.truetype('arialbd.ttf',40);T=800
W=Image.new('RGB',(4*T,2*(T+55)),'white');D=ImageDraw.Draw(W)
for i,c in enumerate(['Whisky','Bege','Camel','Nozes','Branco','Preto','Verde']):
    x,y=(i%4)*T,(i//4)*(T+55);D.text((x+15,y+6),c,fill='black',font=F);W.paste(Image.open(f'previas/{c}.jpg').resize((T,T),Image.LANCZOS),(x,y+55))
W.save(sys.argv[1],quality=92)
Z=Image.new('RGB',(2400,1600),'red')
for i,c in enumerate(['Bege','Branco','Preto']):
    im=Image.open(f'previas/{c}.jpg');Z.paste(im.crop((290,780,1090,1580)),(i*800,0));Z.paste(im.crop((1000,750,1800,1550)),(i*800,800))
Z.save(sys.argv[2],quality=92)
