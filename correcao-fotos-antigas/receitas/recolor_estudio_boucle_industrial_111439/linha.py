# costas: apaga a linha clara entre o tecido e o ferro (sobra da borda). Gera arquivos novos _v2.
import json,glob,os,numpy as np,cv2
from PIL import Image
A=glob.glob('W:/2026/Corre*/_site/Marisa/111439 *')[0].replace(chr(92),'/')+'/'
R=json.load(open('todas.json'))
el=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
m=(np.array(Image.open('m_base_costas.png'))>127).astype(np.uint8)
cob=np.array(Image.open('../../data/mascaras/elisa-54___novas_Bege_costas45_aberto_runkyH0i4_1_v1.png.png').convert('L').resize((1024,1024)),np.float32)/255
tec=(cob>0.5).astype(np.uint8)
# faixa da juncao: logo abaixo do tecido e logo acima do ferro, coluna a coluna
faixa=np.zeros_like(m)
for x in range(m.shape[1]):
    ys=np.where(tec[:,x])[0]
    if not len(ys): continue
    b=ys.max(); f=np.where(m[b-6:b+10,x])[0]
    if len(f): faixa[b-2:b-6+f.min()+3,x]=1
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/k111439/'
for c in ['Bege','Cinza','Grafite','Mostarda','Off White','Pistache','Terra','Verde']:
    r=R[c+'|costas45']; i=np.array(Image.open(A+r).convert('RGB'),np.float32)
    L=cv2.cvtColor(i/255,cv2.COLOR_RGB2LAB)[...,0]
    corpo=cv2.erode(tec,el(7))>0; Lt=float(np.median(L[corpo&(cv2.dilate(m,el(31))>0)]))
    # clara = bem mais clara que o tecido vizinho (ou, nas claras, o filete que nao e tecido nem ferro)
    claro=(faixa>0)&(L>min(Lt+9,93))&(cob<0.97) if Lt<75 else (faixa>0)&(cob<0.35)&(L>45)
    w=cv2.GaussianBlur(cv2.dilate(claro.astype(np.uint8),el(3)).astype(np.float32),(0,0),0.6)*(cv2.dilate(faixa,el(3))>0)
    sombra=np.array([30,31,33],np.float32)
    acima=cv2.warpAffine(i,np.float32([[1,0,0],[0,1,4]]),(1024,1024))
    alvo=np.where((cob>0.6)[...,None],acima*0.8,sombra)
    out=np.clip(i*(1-w[...,None])+alvo*w[...,None]+0.5,0,255).astype(np.uint8)
    novo=r.rsplit('.',1)[0].replace('_v1','')+'_v2.'+r.rsplit('.',1)[1]
    assert not os.path.exists(A+novo); Image.fromarray(out).save(A+novo,quality=95,subsampling=0) if novo.endswith('jpg') else Image.fromarray(out).save(A+novo)
    R[c+'|costas45']=novo; print(c,int(claro.sum()),round(Lt,1))
json.dump(R,open('todas.json','w'),indent=1)
q=Image.new('RGB',(2400,800),'white')
for k,c in enumerate(['Grafite','Mostarda','Terra','Verde','Bege','Cinza','Pistache','Off White']):
    q.paste(Image.open(A+R[c+'|costas45']).convert('RGB').crop((100,560,400,760)).resize((600,400),Image.BICUBIC),((k%4)*600,(k//4)*400))
q.save(S+'linha.jpg',quality=95)
