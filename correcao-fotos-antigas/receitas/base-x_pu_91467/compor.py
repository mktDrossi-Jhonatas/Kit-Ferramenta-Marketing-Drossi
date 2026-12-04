# devolve o estofado aprovado da 92020 sobre a geracao da IA
import glob,numpy as np,cv2
from PIL import Image
D=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/92020 *')[0]+'/_novas/'
A={'frente45':'Bege_frente45_aberto_run5ONkQX_1_v1.png','costas45':'Bege_costas45_aberto_runfLUuyd_1_v1.png'}
ler=lambda p:np.array(Image.open(p).convert('RGB').resize((2048,2048),Image.LANCZOS),np.float32)
for t,f in A.items():
    src=ler(D+f);ia=ler(glob.glob(f'ia/Bege_{t}_*_v1.png')[0])
    m=np.array(Image.open(f'previas/m92020_{t}.png').convert('L'),np.float32)/255
    g=lambda i:cv2.cvtColor(i/255,cv2.COLOR_RGB2GRAY)
    w=np.eye(2,3,dtype=np.float32)
    cc,w=cv2.findTransformECC(g(src),g(ia),w,cv2.MOTION_AFFINE,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,100,1e-6),np.uint8((m>.9)*255),5)
    al=cv2.warpAffine(ia,w,(2048,2048),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    # na borda de baixo nao trazer o filete escuro da base antiga
    L=cv2.cvtColor(src/255,cv2.COLOR_RGB2LAB)[...,0]
    borda=(m>0)&(cv2.erode((m>.5).astype(np.uint8),np.ones((17,17)))==0)
    baixo=(np.roll(m,-18,0)<.3)
    m2=np.where(borda&baixo&(L<60),0,m)
    m2=cv2.GaussianBlur(m2.astype(np.float32),(0,0),.7)
    print(t,'ecc',round(cc,4),np.round(w,4).tolist())
    o=al*(1-m2[...,None])+src*m2[...,None]
    Image.fromarray(np.uint8(o.clip(0,255)+.5)).save(f'previas/Bege_{t}.png')
    Image.fromarray(np.uint8(al.clip(0,255))).save(f'previas/ia_bruta_{t}.png')
im=Image.new('RGB',(2000,2000),'white')
for k,t in enumerate(A):
    im.paste(Image.open(f'previas/ia_bruta_{t}.png').resize((1000,1000),Image.LANCZOS),(k*1000,0))
    im.paste(Image.open(f'previas/Bege_{t}.png').resize((1000,1000),Image.LANCZOS),(k*1000,1000))
im.save('previas/par.jpg',quality=92)
z=Image.new('RGB',(2400,1200),'white')
B={'frente45':[(250,1150,650,1450),(1100,1330,1500,1630),(1450,1100,1850,1400)],'costas45':[(150,1000,550,1300),(1300,1220,1700,1520),(1700,1000,2000,1225)]}
for j,t in enumerate(B):
    for k,b in enumerate(B[t]): z.paste(Image.open(f'previas/Bege_{t}.png').crop(b).resize((800,600),Image.LANCZOS),(k*800,j*600))
z.save('previas/zoom.jpg',quality=92)
