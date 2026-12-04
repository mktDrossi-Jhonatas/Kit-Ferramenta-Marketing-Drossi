# acerta Bege e Branco pela cor do banco (Corano, base preta), poltrona por poltrona, e confere todas as cores
import numpy as np,cv2,sys,json,glob,os
from PIL import Image,ImageDraw,ImageFont
rd=lambda f:np.array(Image.open(f).convert('RGB'),np.float32)/255
LAB=lambda a:cv2.cvtColor(a,cv2.COLOR_RGB2LAB)
bk=json.load(open(glob.glob(os.path.expanduser('~/Downloads/d*Studio_files/recolor-estofado/banco/banco_cores.json'))[0],encoding='utf-8'))['tecidos']['Corano']['cores']
perf={c:bk[c]['bases']['PRETO'] for c in bk}
cena=rd('ia/Whisky_ambiente_kit_limpo_v3.png'); m=np.array(Image.open('previas/masc.png').convert('L'),np.float32)/255
H,W=m.shape; col=np.arange(W)[None,:].repeat(H,0); P=[(m>.99)&(col<1030),(m>.99)&(col>=1030)]
for c,k in [('Bege',.7),('Branco',.6)]:
    t=np.array(perf[c]['perfil']['lab'],np.float32)
    lab=LAB(rd(f'previas_v4/{c}.jpg')); n=lab.copy()
    for i,p in enumerate(P):
        med=np.median(lab[p],0); lado=(col<1030) if i==0 else (col>=1030)
        L=lab[...,0]+(t[0]-med[0]); L=np.where(L>89,89+7*np.tanh((L-89)/7),L)
        n[...,0]=np.where(lado,L,n[...,0])
        for q in (1,2): n[...,q]=np.where(lado,t[q]+(lab[...,q]-med[q])*k,n[...,q])
    o=np.clip(cv2.cvtColor(n,cv2.COLOR_LAB2RGB),0,1)
    Image.fromarray(np.uint8(np.clip((cena*(1-m[...,None])+o*m[...,None])*255+.5,0,255))).save(f'previas_v6/{c}.jpg',quality=95,subsampling=0)
S='../base-alta_poltrona_90889/previas/'
ms=(np.array(Image.open(S+'masc_frente45.png').convert('L'))>240)&(np.array(Image.open(S+'ferro_frente45.png').convert('L'))<10)
amb={c:(f'previas_v6/{c}.jpg' if c in('Bege','Branco') else f'previas_v2/{c}.jpg') for c in perf}
for c in perf:
    t=np.array(perf[c]['perfil']['lab']); s=np.median(LAB(rd(S+f'{c}_frente45.jpg'))[ms],0); a=LAB(rd(amb[c]))
    for nome,v in [('estudio',s),('amb esq',np.median(a[P[0]],0)),('amb dir',np.median(a[P[1]],0))]:
        print(f'{c:7} {nome:8} Lab {v.round(1)} banco {t.round(1)} dE {np.linalg.norm(v-t):.1f}  dE_tom {np.linalg.norm(v[1:]-t[1:]):.1f}')
F=ImageFont.truetype('arialbd.ttf',34)
cores=['Bege','Branco','Whisky','Preto','Verde']
Z=Image.new('RGB',(2200,5*500),'white');D=ImageDraw.Draw(Z)
for i,c in enumerate(cores):
    y=i*500
    for x,t in [(10,f'{c}: banco'),(450,'estúdio'),(900,'ambiente')]: D.text((x,y+6),t,fill='black',font=F)
    im=Image.open(perf[c]['referencia']).convert('RGBA'); f=Image.new('RGBA',im.size,'white'); f.alpha_composite(im); f=f.convert('RGB'); f.thumbnail((430,430)); Z.paste(f,(5,y+55))
    Z.paste(Image.open(S+f'{c}_frente45.jpg').convert('RGB').resize((430,430),Image.LANCZOS),(450,y+55))
    Z.paste(Image.open(amb[c]).crop((220,880,1920,1850)).resize((754,430),Image.LANCZOS),(900,y+55))
    sw=cv2.cvtColor(np.float32([[perf[c]['perfil']['lab']]]),cv2.COLOR_LAB2RGB)[0,0]
    D.rectangle([1690,y+55,1900,y+485],fill=tuple(int(v*255) for v in sw)); D.text((1700,y+6),'amostra',fill='black',font=F)
Z.crop((0,0,1920,2500)).save(sys.argv[1],quality=92)
