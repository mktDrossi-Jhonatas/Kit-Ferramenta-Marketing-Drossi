# 90889 ambiente kit: 6 cores a partir do Whisky aprovado. Local.
import glob,sys,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
src='ia/Whisky_ambiente_kit_limpo_v3.png'
base=np.array(Image.open(src).convert('RGB'),np.float32);H=base.shape[0]
lab=lambda x:cv2.cvtColor((x/255).astype(np.float32),cv2.COLOR_RGB2LAB)
tor=lambda l:np.clip(cv2.cvtColor(l.astype(np.float32),cv2.COLOR_LAB2RGB),0,1)*255
L=lab(base)
S4=4
def T(o,pts): return (np.array([(o[0]+x/2,o[1]+y/2) for x,y in pts],np.float32)*S4).round().astype(np.int32)
oL,oR=(230,920),(1050,970)
estL=[(80,400),(90,385),(120,375),(380,340),(672,310),(678,290),(700,200),(725,120),(750,90),(780,75),(830,70),(1100,82),(1380,96),(1420,108),(1443,130),(1446,200),(1446,352),(1495,355),(1530,368),(1534,385),(1534,676),(1507,690),(1507,908),(1450,925),(1008,1028),(970,1035),(940,1038),(862,1028),(500,980),(170,940),(100,932),(88,925),(80,900)]
estR=[(68,430),(78,418),(110,408),(380,362),(632,322),(636,330),(645,260),(670,140),(690,85),(715,65),(760,55),(900,62),(1200,75),(1500,95),(1535,108),(1550,140),(1550,385),(1590,385),(1650,398),(1662,415),(1662,712),(1640,720),(1638,1018),(1580,1035),(1230,1160),(1182,1185),(1160,1188),(1040,1170),(600,1100),(180,1050),(80,1035),(70,1020),(68,700)]
frL=[[(66,663),(82,663),(82,962),(66,962)],[(82,931),(968,1037),(968,1072),(82,962)],[(971,752),(1460,668),(1547,668),(1547,700),(1460,692),(1010,783),(1010,1100),(968,1100),(968,752)],[(1508,690),(1547,690),(1547,1100),(1508,1100)]]
frR=[[(46,722),(70,722),(70,1075),(46,1075)],[(70,1037),(1182,1188),(1182,1228),(70,1073)],[(1182,853),(1668,708),(1683,712),(1683,1100),(1640,1100),(1640,752),(1226,896),(1226,1230),(1182,1230)]]
# mesa, livro, xicara e pes da mesa na frente da poltrona da esquerda
mesa=[[(1253,590),(1282,573),(1340,570),(1343,560),(1445,543),(1468,538),(1468,478),(1600,470),(1600,668),(1450,673),(1290,657),(1255,625)],[(1272,648),(1299,648),(1299,1100),(1272,1100)],[(1461,668),(1484,668),(1484,1100),(1461,1100)],[(1577,665),(1600,665),(1600,1100),(1577,1100)]]
Z4=lambda: np.zeros((H*S4,H*S4),np.uint8)
down=lambda x: cv2.resize(x,(H,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255
p4=Z4(); cv2.fillPoly(p4,[T(oL,estL)],255); cv2.fillPoly(p4,[T(oR,estR)],255)
f4=Z4()
for q in frL: cv2.fillPoly(f4,[T(oL,q)],255)
for q in frR: cv2.fillPoly(f4,[T(oR,q)],255)
for q in mesa: cv2.fillPoly(f4,[T(oL,q)],255)
P=(down(p4)>.5).astype(np.uint8); fr=down(f4)
gc=np.full((H,H),cv2.GC_BGD,np.uint8)
gc[cv2.dilate(P,np.ones((7,7),np.uint8))>0]=cv2.GC_PR_BGD
gc[P>0]=cv2.GC_PR_FGD
gc[cv2.erode(P,np.ones((13,13),np.uint8))>0]=cv2.GC_FGD
gc[fr>.5]=cv2.GC_BGD
cv2.grabCut(cv2.cvtColor(base.astype(np.uint8),cv2.COLOR_RGB2BGR),gc,None,np.zeros((1,65)),np.zeros((1,65)),5,cv2.GC_INIT_WITH_MASK)
m=((gc==1)|(gc==3)).astype(np.float32)
a2=cv2.resize(m,(H*2,H*2),interpolation=cv2.INTER_LINEAR); a2=(cv2.GaussianBlur(a2,(0,0),3)>.5).astype(np.float32)
m=cv2.resize(a2,(H,H),interpolation=cv2.INTER_AREA)
m=cv2.GaussianBlur(m,(0,0),.6)
# canto de tras do braco direito contra o aparador: contorno desenhado (o grabcut serrilha na madeira)
q4=Z4(); cv2.fillPoly(q4,[T(oR,[(1300,70),(1500,95),(1535,108),(1550,140),(1550,384),(1585,383),(1615,386),(1638,391),(1652,399),(1660,409),(1662,420),(1662,712),(1300,712)])],255)
q=down(q4); zona=np.zeros((H,H),bool); zona[1000:1325,1760:1900]=True
m=np.where(zona,q,m)*(1-fr)
# filetes: couro quente que sobrou colado no ferro tambem muda de cor
perto=(cv2.dilate((fr>.2).astype(np.uint8),np.ones((9,9),np.uint8))>0)&(cv2.dilate((m>.5).astype(np.uint8),np.ones((11,11),np.uint8))>0)&(cv2.dilate(P,np.ones((5,5),np.uint8))>0)
mm=Z4()
for g_ in mesa: cv2.fillPoly(mm,[T(oL,g_)],255)
perto&=~(cv2.dilate((down(mm)>.05).astype(np.uint8),np.ones((15,15),np.uint8))>0)
quente=np.clip((np.hypot(L[...,1],L[...,2])-7)/7,0,1)*np.clip((L[...,0]-5)/6,0,1)
m=np.where(perto,np.maximum(m,quente),m)
# sobras de couro coladas nos pes da mesinha (pes sao cinza; couro tem croma alto)
md=down(mm)
tira=(cv2.dilate((md>.05).astype(np.uint8),np.ones((15,15),np.uint8))>0)&(cv2.dilate(P,np.ones((3,3),np.uint8))>0)
tira[:1255]=False
couro=np.clip((np.hypot(L[...,1],L[...,2])-17)/8,0,1)*np.clip((L[...,0]-5)/6,0,1)*(1-fr)
m=np.where(tira,np.maximum(m,couro),m)
Image.fromarray(np.uint8(m*255)).save('previas/masc.png')
E=cv2.erode((m>.95).astype(np.uint8),np.ones((9,9),np.uint8))>0
Q=[5,15,50,90,99]
qs=np.percentile(L[...,0][E],Q)
S='../base-alta_poltrona_90889/previas/'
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
    im=Image.open(f'previas/{c}.jpg');Z.paste(im.crop((230,920,1030,1720)),(i*800,0));Z.paste(im.crop((1070,970,1870,1770)),(i*800,800))
Z.save(sys.argv[2],quality=92)
