# costas copiadas da 102820 ficam claras ao lado da frente: L do tecido = frente x (costas/frente do Bege)
import json,glob,os,numpy as np,cv2
from PIL import Image
d=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/112056 *')[0]+'/'
F=json.load(open('fontes.json'));R=json.load(open('rec.json'))
lab=lambda p:cv2.cvtColor(np.array(Image.open(p).convert('RGB')).astype(np.float32)/255,cv2.COLOR_RGB2LAB)
cob=np.array(Image.open('../../data/mascaras/elisa-50___novas_Bege_costas45_aberto_runVaGEeZ_1_v1.png.png').convert('L').resize((1024,1024))).astype(np.float32)/255
nuc=cv2.erode((cob>0.99).astype(np.uint8),np.ones((5,5),np.uint8))
fx=cv2.dilate((cob>0.002).astype(np.uint8),np.ones((9,9),np.uint8))
mf=np.array(Image.open('m_frente45_suave.png'))>250
med=lambda p,m:float(np.median(lab(p)[m][:,0]))
K=med(d+F['costas45'],nuc>0)/med(d+F['frente45'],mf);print('K',round(K,3))
os.makedirs('ajc',exist_ok=True);saidas={}
for c in ['Cinza','Grafite','Mostarda','Pistache','Terra','Verde']:
    p=d+R[c+'|costas45'];rgb=np.array(Image.open(p).convert('RGB'))
    m0=med(p,nuc>0);alvo=K*med(d+R[c+'|frente45'],mf)
    enc=cv2.inpaint(rgb,(1-nuc).astype(np.uint8),5,cv2.INPAINT_TELEA).astype(np.float32)/255
    L=cv2.cvtColor(enc,cv2.COLOR_RGB2LAB);g=np.log(alvo/100)/np.log(m0/100);L[...,0]=100*np.clip(L[...,0]/100,0,1)**g
    novo=np.clip(cv2.cvtColor(L,cv2.COLOR_LAB2RGB),0,1)
    fin=np.clip(rgb/255.0+cob[...,None]*(novo-enc),0,1)
    q=f'ajc/{c}_costas45.jpg';Image.fromarray(np.round(fin*255).astype(np.uint8)).save(q,quality=95,subsampling=0);saidas[c]=q
    print(c,round(m0,1),'->',round(alvo,1))
json.dump(saidas,open('ajc.json','w'))
