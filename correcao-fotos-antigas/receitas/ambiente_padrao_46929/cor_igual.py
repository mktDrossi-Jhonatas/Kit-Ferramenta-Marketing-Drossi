# iguala o TOM (a,b) de cada cor do ambiente ao da foto de estúdio do mesmo anúncio; a luz e a sombra não mudam
import numpy as np,cv2,glob,json
from PIL import Image
base=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/46929 *')[0]+'/'
a=json.load(open('atual.json',encoding='utf8'))
rd=lambda p:np.array(Image.open(p).convert('RGB')).astype(np.float32)/255
lab=lambda x:cv2.cvtColor(x.astype(np.float32),cv2.COLOR_RGB2LAB)
cob=np.array(Image.open('masc_amb_suave.png').convert('L')).astype(np.float32)/255
def reg(l,boxes): return np.concatenate([l[y0:y1,x0:x1].reshape(-1,3) for x0,y0,x1,y1 in boxes])
est_box=[(330,565,480,615),(520,400,640,470)]; amb_box=[(720,1275,1000,1305),(950,1080,1200,1150)]
for c in ['Bege','Azul Marinho','Cinza','Grafite','Marrom','Marrom Rato','Preto']:
    n=c.replace(' ','-'); fonte=(f'ambC_{n}.jpg' if c in('Bege','Cinza','Marrom Rato') else f'amb_{n}.jpg')
    e=reg(lab(rd(base+(a['novas']['frente45'] if c=='Bege' else a['cores'][c+'|frente45']))),est_box)
    I=rd(fonte); L=lab(I); m=reg(L,amb_box)
    alvo=np.median(e,0); tem=np.median(m,0)
    ref=max(float(np.median(m[:,0])),8)
    quente=np.array([0.0,0.8 if alvo[0]>40 else 0.0])      # um toque da luz quente da sala nas claras
    for it in range(1):
        d=(alvo[1:]+quente)-tem[1:]
    w=np.clip(L[...,0]/ref,0.45,1.15)[...,None]
    O=L.copy(); O[...,1:]=L[...,1:]+d*w
    if c=='Bege': O[...,0]=np.where(L[...,0]<93,L[...,0]+(93-L[...,0])*0.27*np.clip((L[...,0]-35)/30,0,1),L[...,0])   # clareia o Bege sem apagar a sombra funda
    fin=I*(1-cob[...,None])+np.clip(cv2.cvtColor(O.astype(np.float32),cv2.COLOR_LAB2RGB),0,1)*cob[...,None]
    fin=np.where(cob[...,None]>0.002,fin,I)
    Image.fromarray(np.round(np.clip(fin,0,1)*255).astype(np.uint8)).save(f'ambF/{n}.jpg',quality=95,subsampling=0)
    print(f'{c:12s} estudio ab {alvo[1:].round(1)} antes {tem[1:].round(1)} depois {np.median(reg(lab(fin),amb_box),0)[1:].round(1)}')
