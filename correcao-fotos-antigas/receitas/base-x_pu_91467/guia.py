# guia gratis: apaga a base industrial preta da 92020 e cola a base X dourada aprovada da 60464, encaixada no estofado
import glob,numpy as np,cv2
from PIL import Image
M='W:/2026/Dmov/Corre*/Marisa/'
N=lambda r:glob.glob(M+r+' *')[0]+'/_novas/'
ler=lambda p:np.array(Image.open(p).convert('RGB').resize((2048,2048),Image.LANCZOS),np.float32)
el=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
A={'frente45':('Bege_frente45_aberto_run5ONkQX_1_v1.png','Bege_frente45_base-corrigida_v3.png'),
   'costas45':('Bege_costas45_aberto_runfLUuyd_1_v1.png','Bege_costas45v2_2k_LiGokw_v3.png')}
for t,(a,b) in A.items():
    d=ler(N('92020')+a); g=ler(N('60464')+b)
    md=np.array(Image.open(glob.glob(f'../../data/mascaras/marisa-14__*{a}.png')[0]).convert('L').resize((2048,2048)),np.float32)/255
    mg=np.array(Image.open(f'../recolor_estudio_basex_60504/m_{t}_suave.png').convert('L').resize((2048,2048)),np.float32)/255
    Image.fromarray(np.uint8(md*255)).save(f'previas/m92020_{t}.png')
    def box(m):
        y,x=np.where(m>.5);return x.min(),y.min(),x.max(),y.max()
    a0,b0,a1,b1=box(md);c0,d0,c1,d1=box(mg)
    sx=(a1-a0)/(c1-c0);sy=(b1-b0)/(d1-d0)
    W=np.float32([[sx,0,a0-sx*c0],[0,sy,b0-sy*d0]])
    print(t,box(md),box(mg),round(sx,3),round(sy,3))
    # fundo sem a base preta
    lab=cv2.cvtColor(d/255,cv2.COLOR_RGB2LAB)
    fora=cv2.dilate((md>.02).astype(np.uint8),el(5))==0
    preto=cv2.dilate(((lab[...,0]<80)&fora).astype(np.uint8),el(31))>0
    p=(fora&~preto).astype(np.float32)
    f=cv2.GaussianBlur(d*p[...,None],(0,0),40)/np.maximum(cv2.GaussianBlur(p,(0,0),40),1e-4)[...,None]
    G=lambda s:(cv2.GaussianBlur(d*p[...,None],(0,0),s),cv2.GaussianBlur(p,(0,0),s))
    n2,w2=G(150); wp=cv2.GaussianBlur(p,(0,0),40)
    f=np.where((wp>.05)[...,None],f,n2/np.maximum(w2,1e-6)[...,None])
    limpo=np.where((preto&fora)[...,None],f,d)
    lg=cv2.cvtColor(g/255,cv2.COLOR_RGB2LAB)
    ouro=((lg[...,2]>18)&(mg<.5)).astype(np.uint8)
    ouro=cv2.morphologyEx(ouro,cv2.MORPH_CLOSE,el(9))
    al=cv2.GaussianBlur(ouro.astype(np.float32),(0,0),1)
    gw=cv2.warpAffine(g,W,(2048,2048),flags=cv2.INTER_CUBIC,borderValue=(255,255,255))
    aw=cv2.warpAffine(al,W,(2048,2048))*(1-md)
    o=limpo*(1-aw[...,None])+gw*aw[...,None]
    Image.fromarray(np.uint8(o.clip(0,255)+.5)).save(f'previas/guia_{t}.png')
im=Image.new('RGB',(2000,1000),'white')
for k,t in enumerate(A): im.paste(Image.open(f'previas/guia_{t}.png').resize((1000,1000),Image.LANCZOS),(k*1000,0))
im.save('previas/guia_par.jpg',quality=90)
