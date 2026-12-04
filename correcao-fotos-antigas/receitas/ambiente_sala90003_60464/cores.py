# ambientes 60464: sala com base X (IA) + estofado das 7 cores JA APROVADAS na 90003, pela mascara dela. Gratis.
import glob,os,numpy as np,cv2
from PIL import Image,ImageDraw
A=os.path.dirname(os.path.abspath(__file__))+'/'
S='C:/Users/USER/AppData/Local/Temp/claude/24e6ce73db33f066/58790aa4-2b5c-4086-ac1d-2a88d482fac1/scratchpad/fix/'
D=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/90003 *')[0]+'/_novas/'
rgb=lambda p:np.array(Image.open(p).convert('RGB'),np.float32)
n=rgb(open(A+'saida_base.txt',encoding='utf-8').read().strip());H,W=n.shape[:2]
m=np.array(Image.open(A+'masc_90003_suave.png').convert('L').resize((W,H)),np.float32)/255
# devolve a sombra da poltrona no tapete (baixa frequencia da sala aprovada; pernas velhas e tubos novos fora da conta)
orig=rgb(D+'Grafite_ambiente_sala_v1.jpg');yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
velha=np.zeros((H,W),np.uint8)
for pl in ([(615,1480),(832,1590),(1370,1530),(1370,1596),(836,1656),(615,1556)],[(636,1530),(706,1550),(684,1718),(622,1718)],[(810,1620),(890,1620),(882,1852),(812,1852)],[(1280,1560),(1358,1560),(1358,1772),(1292,1772)],[(1044,1590),(1108,1590),(1104,1668),(1044,1668)]):
    cv2.fillPoly(velha,[np.int32(pl)],255)
hsv=cv2.cvtColor(np.float32(n)/255,cv2.COLOR_RGB2HSV)
tubo=((hsv[...,1]>.30)&(yy>1505)&(xx>600)&(xx<1400)).astype(np.uint8)
tubo=cv2.dilate(cv2.morphologyEx(tubo,cv2.MORPH_OPEN,np.ones((5,5),np.uint8)),np.ones((19,19),np.uint8))
val=((velha==0)&(tubo==0)&(m<.01)&(yy>1548)).astype(np.float32)
lum=lambda i:i@np.float32([.3,.59,.11])
nb=lambda i,s_:cv2.GaussianBlur(i*val,(0,0),s_)/np.maximum(cv2.GaussianBlur(val,(0,0),s_),1e-3)
razao=np.clip(nb(lum(orig),16)/np.maximum(nb(lum(n),16),1),.55,1.02)
zona=np.clip(1-((xx-960)/470)**2-((yy-1715)/165)**2,0,1);zona=np.clip(zona*2.2,0,1)
zona=cv2.GaussianBlur(zona*(yy>1548),(0,0),14)
g_=1+(razao-1)*zona
tb=cv2.GaussianBlur((tubo>0).astype(np.float32),(0,0),3)*0
n=n*g_[...,None]
print('sombra: razao minima',round(float(g_.min()),2));v_=np.hstack([np.uint8(g_[1480:1960,500:1500]*255),np.uint8(val[1480:1960,500:1500]*255),np.uint8(np.clip(razao,0,1)[1480:1960,500:1500]*255)]);Image.fromarray(v_).save(S+'dbg.png')
cores=['Bege','Azul-Marinho','Cinza','Grafite','Marrom','Marrom-Rato','Preto']
os.makedirs(A+'previas',exist_ok=True)
# fundo sem o estofado da IA na franja da borda: vem de fora do estofado
def estende(img,p,s):
    p=p.astype(np.float32);a=cv2.GaussianBlur(img*p[...,None],(0,0),s);d=cv2.GaussianBlur(p,(0,0),s)
    r=a/np.maximum(d,1e-4)[...,None];return np.where((p>.5)[...,None],img,np.where((d>2e-3)[...,None],r,img))
fora=cv2.dilate((m>.25).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))==0
sala=estende(n,fora,1.5)
sala+=((~fora)&(m<.98))[...,None]*cv2.GaussianBlur(np.random.default_rng(4).normal(0,9,(H,W)).astype(np.float32),(0,0),.8)[...,None]
dentro=cv2.erode((m>.98).astype(np.uint8),np.ones((5,5),np.uint8))
for c in cores:
    o=rgb(D+c+'_ambiente_sala_v1.jpg')
    cor=estende(o,dentro>0,1.6)
    out=sala*(1-m[...,None])+cor*m[...,None]
    Image.fromarray(np.clip(out+.5,0,255).astype(np.uint8)).save(A+f'previas/{c}_ambiente_base-x_v1.jpg',quality=95,subsampling=0)

P=lambda c:Image.open(A+f'previas/{c}_ambiente_base-x_v1.jpg')
z=Image.new('RGB',(2800,1480),'white');d=ImageDraw.Draw(z);q=Image.new('RGB',(7*480,800),'white');e=ImageDraw.Draw(q)
for k,c in enumerate(cores+['ref']):
    im=P(c) if c!='ref' else Image.open(D+'Bege_ambiente_sala_v1.jpg').convert('RGB')
    z.paste(im.resize((690,690),Image.LANCZOS),(k%4*700,k//4*740+30));d.text((k%4*700+6,k//4*740+8),c if c!='ref' else '90003 aprovada (Bege)',fill='black')
    if k<7:
        for j,bx in enumerate(((600,1470,1400,1850),(580,1080,1400,1560))): q.paste(im.crop(bx).resize((475,int(475*(bx[3]-bx[1])/(bx[2]-bx[0]))),Image.LANCZOS),(k*480,j*260+20))
        e.text((k*480+4,4),c,fill='black')
z.save(S+'60464_ambientes.jpg',quality=93);q.save(S+'60464_ambientes_zoom.jpg',quality=94)
t=Image.new('RGB',(2000,1500))
for k,(c,bx) in enumerate((('Bege',(610,1500,1110,1620)),('Bege',(900,1500,1400,1620)),('Preto',(610,1500,1110,1620)),('Cinza',(900,1500,1400,1620)),('Bege',(580,1090,1080,1210)))): t.paste(P(c).crop(bx).resize((2000,480),Image.LANCZOS).crop((0,0,2000,480)).resize((1250,300)),(0,k*300)); t.paste(P('Marrom-Rato' if k<4 else 'Azul-Marinho').crop((bx[0],bx[1],bx[0]+300,bx[3])).resize((745,298),Image.LANCZOS),(1255,k*300))
t.save(S+'amb9_borda.png')
m_=cv2.erode((m>.99).astype(np.uint8),np.ones((7,7)))>0
for c in cores:
    a=np.array(P(c)).astype(np.float32);b=rgb(D+c+'_ambiente_sala_v1.jpg')
    La,Lb=[cv2.cvtColor(np.float32(x[m_])[None]/255,cv2.COLOR_RGB2LAB)[0].mean(0) for x in (a,b)]
    print(c,'dif media',round(float(np.abs(a-b)[m_].mean()),2),'Lab',np.round(La,1),np.round(Lb,1))
g=rgb(D+'Grafite_ambiente_sala_v1.jpg')
for nome,bx in (('tudo',(0,0,2048,2048)),('poltrona',(620,1120,1360,1500)),('parede',(500,150,1400,1000)),('tapete',(300,1860,1700,1950))):
    u,v=[cv2.cvtColor(np.uint8(i_[bx[1]:bx[3],bx[0]:bx[2]]),cv2.COLOR_RGB2GRAY).astype(np.float32) for i_ in (g,n)]
    print(nome,[round(x,2) for x in cv2.phaseCorrelate(u,v,cv2.createHanningWindow(u.shape[::-1],cv2.CV_32F))[0]])
