# Teste 60477: base X dourada -> preta (local, sem credito). Le as fotos aprovadas da 60464; grava so no scratchpad.
import glob,os,numpy as np,cv2
from PIL import Image,ImageDraw
O='C:/Users/USER/AppData/Local/Temp/claude/24e6ce73db33f066/58790aa4-2b5c-4086-ac1d-2a88d482fac1/scratchpad/fix/'
W_='W:/2026/Dmov/Corre*Fotos/Marisa/'
D=glob.glob(W_+'60464 *')[0]+'/_novas/'
R=os.path.expanduser('~/Desktop/Projeto/Kit-Ferramenta-Marketing-Drossi/correcao-fotos-antigas/receitas/')
ler=lambda p:np.array(Image.open(p).convert('RGB'),np.float32)
def lab(i): return cv2.cvtColor(np.float32(i)/255,cv2.COLOR_RGB2LAB)
def rgb(l): return np.clip(cv2.cvtColor(np.float32(l),cv2.COLOR_LAB2RGB),0,1)*255
mk=lambda p:np.array(Image.open(p).convert('L').resize((2048,2048)),np.float32)/255
M={'frente45':mk(R+'recolor_estudio_basex_60504/m_frente45_suave.png'),'costas45':mk(R+'recolor_estudio_basex_60504/m_costas45_suave.png')}
def norm(i,p,s):
    n=cv2.GaussianBlur(i*(p[...,None] if i.ndim==3 else p),(0,0),s);d=cv2.GaussianBlur(p,(0,0),s);return n/np.maximum(d[...,None] if i.ndim==3 else d,1e-4)
# alvo: preto da base da 37010 aprovada (frente Preto/Bege, pernas)
ref=None
def alpha_base(t):
    # a base e a mesma em todas as cores: o molde sai da foto azul (tecido longe do dourado) e vale para todas
    l=lab(ler(D+f'Azul-Marinho_{t}_base-corrigida_v3.jpg'));C=np.hypot(l[...,1],l[...,2])
    yy=np.mgrid[0:2048,0:2048][0]
    hue_ok=(l[...,2]>4)&(l[...,1]>-6)
    a=np.clip((C-7.5)/10,0,1)*hue_ok*(yy>1040)
    a*=1-np.clip(M[t]*1.0,0,1)*(cv2.erode((M[t]>.5).astype(np.uint8),np.ones((3,3)))>0)
    n,lb,st,_=cv2.connectedComponentsWithStats((a>.35).astype(np.uint8))
    k=np.zeros(n,bool);k[1:]=st[1:,4]>1500
    reg=cv2.dilate(k[lb].astype(np.uint8),np.ones((9,9)))>0
    a=a*reg
    # miolo cheio (brilhos/sombras do tubo com pouca cor)
    cheio=cv2.morphologyEx((a>.6).astype(np.uint8),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))
    a=np.maximum(a,cv2.GaussianBlur(cv2.erode(cheio,np.ones((3,3))).astype(np.float32),(0,0),.7))
    return np.float32(a)
def troca(img,a):
    l=lab(img)
    miolo=(a>.92).astype(np.float32)
    Lb=np.where(miolo>0,l[...,0],norm(l[...,0],miolo,2.5))
    fora=(cv2.dilate((a>.03).astype(np.uint8),np.ones((5,5)))==0).astype(np.float32)
    fundo=l.copy();z=(fora<.5);f=norm(l,fora,4.0);fundo[z]=f[z]
    q=np.percentile(Lb[miolo>0],[2,50,98])
    x=np.interp(Lb,[q[0],q[1],q[2],q[2]+15],[9,18,33,42])
    novo=np.stack([x,np.zeros_like(x)+.2,np.zeros_like(x)+.4],-1)
    o=rgb(fundo)*(1-a[...,None])+rgb(novo)*a[...,None]
    # reflexo dourado no piso/tecido logo em volta: tira so a cor
    anel=cv2.GaussianBlur((cv2.dilate((a>.2).astype(np.uint8),np.ones((15,15)))>0).astype(np.float32),(0,0),4)
    mud=np.maximum(a,(cv2.dilate((a>.03).astype(np.uint8),np.ones((5,5)))>0)*1.0);mud=np.clip(cv2.GaussianBlur(np.float32(mud),(0,0),.8),0,1)
    return img*(1-mud[...,None])+o*mud[...,None]
T={t:alpha_base(t) for t in M}
for t in T: Image.fromarray(np.uint8(T[t]*255)).save(O+f'p_alpha_{t}.png')
for c in ('Bege','Azul-Marinho','Preto'):
    for t in T:
        f=D+({'frente45':'Bege_frente45_base-corrigida_v3.png','costas45':'Bege_costas45v2_2k_LiGokw_v3.png'}[t] if c=='Bege' else f'{c}_{t}_base-corrigida_v3.jpg')
        Image.fromarray(np.uint8(np.clip(troca(ler(f),T[t])+.5,0,255))).save(O+f'p_{c}_{t}.png')
s=glob.glob(W_+'60477 *')[0]+'/Bege/';r37=glob.glob(W_+'37010 *')[0]+'/'
im=Image.new('RGB',(2800,2160),'white');d=ImageDraw.Draw(im)
def put(i,x,y,t,bx=None,w=690,h=690):
    i=i.crop(bx) if bx else i;r=min(w/i.width,h/i.height);im.paste(i.resize((int(i.width*r),int(i.height*r)),Image.LANCZOS),(x,y+22));d.text((x+4,y+5),t,fill='black')
L=[(s+'foto_02.jpg','SITE 60477 frente'),(O+'p_Bege_frente45.png','TESTE Bege frente'),(O+'p_Azul-Marinho_frente45.png','TESTE Azul frente'),(O+'p_Preto_frente45.png','TESTE Preto frente'),(s+'foto_07.jpg','SITE 60477 costas'),(O+'p_Bege_costas45.png','TESTE Bege costas'),(O+'p_Azul-Marinho_costas45.png','TESTE Azul costas'),(O+'p_Preto_costas45.png','TESTE Preto costas')]
for k,(p,t) in enumerate(L): put(Image.open(p).convert('RGB'),k%4*700,k//4*720,t)
put(Image.open(O+'p_Bege_frente45.png'),0,1440,'zoom Bege frente',(250,1150,1500,2000));put(Image.open(O+'p_Bege_costas45.png'),700,1440,'zoom Bege costas',(800,1270,1400,1920))
put(Image.open(O+'p_Preto_costas45.png'),1400,1440,'zoom Preto costas',(180,1040,700,1700));put(Image.open(s+'foto_07.jpg').convert('RGB'),2100,1440,'zoom site costas',(60,500,900,960))
im.save(O+'60477_teste.png')
