# costas: tom igualado a frente (K = costas/frente do Bege). Off White: do Bege. Salva arquivos novos e monta a folha.
import json,glob,os,numpy as np,cv2
from PIL import Image, ImageDraw, ImageFont, ImageOps
def d(p): return glob.glob('W:/2026/Corre*/_site/'+p)[0].replace(chr(92),'/')+'/'
A=d('Marisa/111439 *'); F=json.load(open('fontes.json')); R=json.load(open('rec.json'))
lab=lambda p:cv2.cvtColor(np.array(Image.open(p).convert('RGB'),np.float32)/255,cv2.COLOR_RGB2LAB)
mcos='../../data/mascaras/elisa-54___novas_Bege_costas45_aberto_runkyH0i4_1_v1.png.png'
cob=np.array(Image.open(mcos).convert('L').resize((1024,1024)),np.float32)/255
nuc=cv2.erode((cob>0.99).astype(np.uint8),np.ones((5,5),np.uint8))
mf=np.array(Image.open('m_frente45_suave.png'))>250
med=lambda p,m:float(np.median(lab(p)[m][:,0]))
def salvar(rel,arr):
    assert not os.path.exists(A+rel),rel
    Image.fromarray(arr).save(A+rel,quality=95,subsampling=0) if rel.endswith('jpg') else Image.fromarray(arr).save(A+rel)
F['costas45']='_novas/Bege_costas45_elisa102582_v1.png'; salvar(F['costas45'],np.array(Image.open('costas_preta/Bege.png').convert('RGB')))
K=med(A+F['costas45'],nuc>0)/med(A+F['frente45'],mf); print('K',round(K,3))
for c in ['Cinza','Grafite','Mostarda','Pistache','Terra','Verde']:
    p=f'costas_preta/{c}.png'; rgb=np.array(Image.open(p).convert('RGB'))
    m0=med(p,nuc>0); alvo=K*med(A+R[c+'|frente45'],mf)
    enc=cv2.inpaint(rgb,(1-nuc).astype(np.uint8),5,cv2.INPAINT_TELEA).astype(np.float32)/255
    L=cv2.cvtColor(enc,cv2.COLOR_RGB2LAB); g=np.log(alvo/100)/np.log(m0/100); L[...,0]=100*np.clip(L[...,0]/100,0,1)**g
    novo=np.clip(cv2.cvtColor(L,cv2.COLOR_LAB2RGB),0,1)
    fin=np.clip(rgb/255.0+cob[...,None]*(novo-enc),0,1)
    R[c+'|costas45']=f'_novas/{c}_costas45_elisa102582_v1.jpg'; salvar(R[c+'|costas45'],np.round(fin*255).astype(np.uint8)); print(c,round(m0,1),'->',round(alvo,1))
for t,mp in [('frente45','m_frente45_suave.png'),('costas45',mcos)]:
    i=np.array(Image.open(A+F[t]).convert('RGB'),np.float32)/255; H,W=i.shape[:2]
    a=np.array(Image.open(mp).convert('L').resize((W,H)),np.float32)/255
    l=cv2.cvtColor(i,cv2.COLOR_RGB2LAB); n=l.copy(); k=a>0.9; mb=float(np.median(l[...,2][k])); L=l[...,0]
    n[...,0]=L+(100-L)*0.28*np.clip((L-20)/50,0,1); n[...,1]=l[...,1]*0.2-0.2; n[...,2]=(l[...,2]-mb)*0.35+1.3
    out=np.clip((i+a[...,None]*(cv2.cvtColor(n,cv2.COLOR_LAB2RGB)-i))*255+0.5,0,255).astype(np.uint8)
    R['Off White|'+t]=f'_novas/Off-White_{t}_local_v1.jpg'; salvar(R['Off White|'+t],out)
R['Bege|frente45']=F['frente45']; R['Bege|costas45']=F['costas45']
json.dump(R,open('todas.json','w'),indent=1)
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/k111439/'
G=ImageFont.truetype('arial.ttf',23); cores=['Bege','Cinza','Grafite','Mostarda','Off White','Pistache','Terra','Verde']
z=Image.new('RGB',(4*500,4*525+30),'white'); D=ImageDraw.Draw(z)
B=json.load(open('C:/Users/USER/Downloads/d Rossi · Studio_files/recolor-estofado/banco/banco_cores.json',encoding='utf-8'))['tecidos']['Boucle']['cores']
for k,c in enumerate(cores):
    x=(k%4)*500; base=(k//4)*1050
    for j,t in enumerate(['frente45','costas45']):
        y=base+j*525; D.text((x+10,y+4),c+' '+t[:6],font=G,fill='black'); z.paste(ImageOps.contain(Image.open(A+R[c+'|'+t]).convert('RGB'),(495,495)),(x,y+28))
    if c in B: print(c,'frente',np.round(np.median(lab(A+R[c+'|frente45'])[mf],0),1),'banco',np.round(B[c]['bases']['PRETO']['perfil']['lab'],1))
z.crop((0,0,2000,2100)).save(S+'111439_cores.jpg',quality=92)
q=Image.new('RGB',(2400,1200),'white')
for k,c in enumerate(['Grafite','Mostarda','Terra','Verde']):
    q.paste(Image.open(A+R[c+'|frente45']).convert('RGB').crop((350,500,1650,1800)).resize((600,600),Image.LANCZOS),(k*600,0))
    q.paste(Image.open(A+R[c+'|costas45']).convert('RGB').crop((80,230,720,870)).resize((600,600),Image.LANCZOS),(k*600,600))
q.save(S+'111439_cores_zoom.jpg',quality=93)
