# costas: filete claro entre tecido e barra = pixels claros presos entre os dois, coluna a coluna. Preenche com a cor vizinha. Arquivos _v3.
import json,glob,numpy as np,cv2,os
from PIL import Image
A=glob.glob('W:/2026/Corre*/_site/Marisa/111439 *')[0].replace(chr(92),'/')+'/'
R=json.load(open('todas.json'))
cob=np.array(Image.open('../../data/mascaras/elisa-54___novas_Bege_costas45_aberto_runkyH0i4_1_v1.png.png').convert('L').resize((1024,1024)),np.float32)/255
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/k111439/'
cores=['Bege','Cinza','Grafite','Mostarda','Off White','Pistache','Terra','Verde']
base=np.array(Image.open('costas_preta/Bege.png').convert('RGB'),np.float32)
ferro=cv2.cvtColor(base/255,cv2.COLOR_RGB2LAB)[...,0]<32
for c in cores:
    r=R[c+'|costas45']; v1=r.replace('_v2.','_v1.') if c!='Off White' else '_novas/Off-White_costas45_local_v1.jpg'
    if c=='Bege': v1='_novas/Bege_costas45_elisa102582_v1.png'
    i=np.array(Image.open(A+v1).convert('RGB'),np.float32); L=cv2.cvtColor(i/255,cv2.COLOR_RGB2LAB)[...,0]; out=i.copy(); n=0
    for x in range(70,960):
        ys=np.where(cob[:,x]>0.5)[0]
        if not len(ys): continue
        b=ys.max()
        if b<450 or b>1000: continue
        f=np.where(ferro[b-3:b+9,x])[0]
        if not len(f): continue
        topo=b-3+f.min()               # primeiro pixel de ferro
        y0=b-4
        if topo<=y0: continue
        cima=i[y0-3:y0,x].mean(0); Lc=cv2.cvtColor((cima[None,None]/255).astype(np.float32),cv2.COLOR_RGB2LAB)[0,0,0]
        for y in range(y0,topo+1):
            if L[y,x]>Lc+5 or (cob[y,x]<0.5 and L[y,x]>34):
                t=np.clip((y-y0)/max(topo-y0,1),0,1)
                out[y,x]=cima*(0.85-0.35*t)+np.array([34,35,37])*(0.15+0.35*t); n+=1
    suave=cv2.GaussianBlur(out,(3,1),0.6)
    mud=cv2.dilate((np.abs(out-i).sum(2)>3).astype(np.uint8),np.ones((1,3),np.uint8))>0
    out[mud]=suave[mud]
    novo=v1.replace('_v1.','_v3.'); assert not os.path.exists(A+novo)
    im=Image.fromarray(np.clip(out+0.5,0,255).astype(np.uint8)); im.save(A+novo,quality=95,subsampling=0) if novo.endswith('jpg') else im.save(A+novo)
    R[c+'|costas45']=novo; print(c,n)
json.dump(R,open('todas.json','w'),indent=1)
q=Image.new('RGB',(2400,800),'white')
for k,c in enumerate(['Grafite','Mostarda','Terra','Verde','Bege','Cinza','Pistache','Off White']):
    q.paste(Image.open(A+R[c+'|costas45']).convert('RGB').crop((100,560,400,760)).resize((600,400),Image.BICUBIC),((k%4)*600,(k//4)*400))
q.save(S+'linha.jpg',quality=95)
