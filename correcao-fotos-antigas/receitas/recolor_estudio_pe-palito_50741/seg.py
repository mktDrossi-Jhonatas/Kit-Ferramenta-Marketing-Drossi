import json,glob,numpy as np,cv2
from PIL import Image
d=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/50741 *')[0]+'/'
F=json.load(open('fontes.json'));E=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
for t,f in F.items():
    rgb=np.array(Image.open(d+f).convert('RGB'));L=cv2.cvtColor(rgb.astype(np.float32)/255,cv2.COLOR_RGB2LAB)
    m=(np.array(Image.open(f'm_{t}_orig.png').convert('L'))>127).astype(np.uint8)
    perto=cv2.dilate(m,E(81));cor=((L[...,2]>3.0)&(L[...,2]<28)&(L[...,0]>22)).astype(np.uint8)
    gc=np.full(m.shape,cv2.GC_BGD,np.uint8);gc[perto>0]=cv2.GC_PR_BGD
    gc[(cor>0)&(perto>0)]=cv2.GC_PR_FGD;gc[(cv2.erode(m,E(11))>0)&(L[...,0]>30)]=cv2.GC_FGD
    gc[(L[...,0]<22)|(L[...,2]>32)]=cv2.GC_BGD
    bg=np.zeros((1,65));fg=np.zeros((1,65))
    sm=lambda x,i:cv2.resize(x,(1024,1024),interpolation=i)
    g1=sm(gc,cv2.INTER_NEAREST);cv2.grabCut(cv2.cvtColor(sm(rgb,cv2.INTER_AREA),cv2.COLOR_RGB2BGR),g1,None,bg,fg,4,cv2.GC_INIT_WITH_MASK)
    r=cv2.resize(((g1==1)|(g1==3)).astype(np.uint8),(2048,2048),interpolation=cv2.INTER_NEAREST)
    # faixa de borda decidida em 2048 pela cor
    nuc=cv2.erode(r,E(9));fx=cv2.dilate(r,E(9))
    o=np.where(nuc>0,1,np.where(fx>0,((cv2.GaussianBlur(L[...,2],(0,0),1.0)>3.2)&(L[...,2]<30)&(L[...,0]>25)).astype(np.uint8),0)).astype(np.uint8)
    o[(L[...,0]<22)|(L[...,2]>32)]=0
    o=cv2.morphologyEx(cv2.morphologyEx(o,cv2.MORPH_OPEN,E(3)),cv2.MORPH_CLOSE,E(5));o[(L[...,0]<22)|(L[...,2]>32)]=0
    n,lab,st,_=cv2.connectedComponentsWithStats(o)
    o=np.isin(lab,[i for i in range(1,n) if st[i,4]>3000]).astype(np.uint8)
    Image.fromarray(o*255).save(f'm_{t}_seg.png')
