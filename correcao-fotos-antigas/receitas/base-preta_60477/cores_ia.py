# 6 cores: estofado aprovado da 60464 sobre a base preta da Bege aprovada. Local, sem credito.
import glob,numpy as np,cv2
from PIL import Image,ImageDraw
D=glob.glob('W:/2026/Dmov/Corre*/Marisa/60464 *')[0]+'/_novas/'
ler=lambda p:np.array(Image.open(p).convert('RGB').resize((2048,2048),Image.LANCZOS),np.float32)
CORES=['Azul-Marinho','Cinza','Grafite','Marrom','Marrom-Rato','Preto']
el=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
for t in ('frente45','costas45'):
    base=ler(f'previas/60477_ia_Bege_{t}.jpg')
    m=np.array(Image.open(f'../recolor_estudio_basex_60504/m_{t}_suave.png').convert('L').resize((2048,2048)),np.float32)/255
    lab=cv2.cvtColor(base/255,cv2.COLOR_RGB2LAB)
    dentro=(m>.02).astype(np.uint8)
    anel=cv2.dilate(dentro,el(11))>0
    tubo=lab[...,0]<55
    # resto bege da geracao em volta do estofado: refaz com o fundo de fora do anel
    suja=anel&~(tubo&(m<.5))
    p=(~anel&~tubo).astype(np.float32)
    f=cv2.GaussianBlur(base*p[...,None],(0,0),6)/np.maximum(cv2.GaussianBlur(p,(0,0),6),1e-4)[...,None]
    fundo=np.where(suja[...,None],f,base)
    # fresta clara entre o tecido e o topo das pernas: prolonga o tubo ate o tecido
    escuro=(lab[...,0]<45)&(m<.2)
    achou=np.zeros_like(m,bool)
    perto=np.zeros_like(m,bool)
    for k in range(1,15): perto|=np.roll(m,k,0)>.5
    for k in range(1,15):
        g=(~achou)&perto&(m<.98)&np.roll(escuro,-k,0)
        v=np.roll(base,-(k+2),0)
        fundo=np.where(g[...,None],v*.95,fundo);achou|=g
    for c in CORES:
        cor=ler(D+f'{c}_{t}_base-corrigida_v3.jpg')
        o=fundo*(1-m[...,None])+cor*m[...,None]
        # fio dourado que sobra da foto de origem na juncao: vira sombra do tubo
        z=cv2.dilate(achou.astype(np.uint8),el(7))>0
        lc=cv2.cvtColor(cor/255,cv2.COLOR_RGB2LAB); lo=cv2.cvtColor(np.float32(o)/255,cv2.COLOR_RGB2LAB)
        ref=np.median(lc[(m>.99)&(np.arange(2048)[:,None]>1000)],0)
        fio=z&(lo[...,2]>max(ref[2]+5,5))
        o=np.where(fio[...,None],np.float32([30,30,31]),o)
        print(c,t,'fio px',int(fio.sum()))
        Image.fromarray(np.uint8(o.clip(0,255)+.5)).save(f'previas/60477_ia_{c}_{t}.jpg',quality=95)
for t in ('frente45','costas45'):
    im=Image.new('RGB',(2800,1440),'white');d=ImageDraw.Draw(im)
    for k,c in enumerate(['Bege']+CORES):
        im.paste(Image.open(f'previas/60477_ia_{c}_{t}.jpg').resize((700,700),Image.LANCZOS),(k%4*700,k//4*720+20));d.text((k%4*700+8,k//4*720+6),c,fill='black')
    im.save(f'previas/grade_{t}.jpg',quality=93)
z=Image.new('RGB',(2400,1200),'white')
B={'frente45':[(310,1190,480,1300),(1000,1380,1170,1490),(1500,1280,1670,1390),(1310,1370,1480,1480)],'costas45':[(300,1060,470,1170),(780,1240,950,1350),(1040,1250,1210,1360),(1800,1090,1970,1200)]}
for i,c in enumerate(('Preto','Azul-Marinho')):
    for j,t in enumerate(B):
        for k,b in enumerate(B[t]):
            z.paste(Image.open(f'previas/60477_ia_{c}_{t}.jpg').crop(b).resize((300,194),Image.NEAREST),(j*1200+k*300,i*200))
z.crop((0,0,2400,400)).save('previas/bordas.png')
