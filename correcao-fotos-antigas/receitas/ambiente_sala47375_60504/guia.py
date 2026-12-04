# Guia para a troca de base no ambiente: apaga a base preta da sala aprovada da 47375 e desenha o X dourado na geometria certa. Local.
import glob,numpy as np,cv2
from PIL import Image
O='C:/Users/USER/AppData/Local/Temp/claude/24e6ce73db33f066/58790aa4-2b5c-4086-ac1d-2a88d482fac1/scratchpad/fix/'
f=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/47375 *')[0]+'/_novas/Grafite_ambiente_sala3_v1.jpg'
src=np.array(Image.open(f).convert('RGB'));H,W=src.shape[:2]
# pes (chao) e topo das pernas: L esquerda, N perto, R direita, B tras
C=[dict(L=(297,1431,1597),N=(446,1509,1696),R=(850,1456,1628),B=(665,1480,1542),edge=[(282,1428),(437,1508),(866,1455)],lado='E'),
   dict(L=(1218,1455,1628),N=(1622,1511,1698),R=(1786,1434,1597),B=(1417,1480,1543),edge=[(1201,1454),(1633,1510),(1801,1425)],lado='D')]
er=np.zeros((H,W),np.uint8);keep=np.zeros((H,W),np.uint8)
for c in C:
    pl=np.int32([(c['edge'][0][0],1200)]+[(x,y) for x,y in c['edge']]+[(c['edge'][-1][0],1200)])
    cv2.fillPoly(keep,[pl],255)
    P=lambda k,i:(c[k][0],c[k][i])
    for k in 'LNRB': cv2.line(er,P(k,1),P(k,2),255,26)
    par=[('L','N'),('B','R')] if c['lado']=='E' else [('L','B'),('N','R')]
    for a,b in par: cv2.line(er,P(a,2),P(b,2),255,30)
    e=c['edge']
    for i in range(2): cv2.line(er,(e[i][0],e[i][1]+7),(e[i+1][0],e[i+1][1]+7),255,22)
er[keep>0]=0
er=cv2.dilate(er,np.ones((5,5),np.uint8));er[keep>0]=0
out=cv2.inpaint(src,er,9,cv2.INPAINT_TELEA).astype(np.float32)
rng=np.random.default_rng(1);tex=cv2.GaussianBlur(rng.normal(0,26,(H,W)).astype(np.float32),(0,0),1.2)
out+=(tex*(cv2.GaussianBlur(er,(0,0),2)/255))[...,None]
Image.fromarray(np.clip(out,0,255).astype(np.uint8)).save(O+'sala_sem_base.png')
S=3
def caminho(a,b,r=34):
    # a,b = (x,ytopo,ypiso): perna a desce, dobra, barra no chao, dobra, perna b sobe
    pa=np.array([a[0],a[1]],float);qa=np.array([a[0],a[2]],float);qb=np.array([b[0],b[2]],float);pb=np.array([b[0],b[1]],float)
    d=(qb-qa)/np.linalg.norm(qb-qa);pts=[pa]
    def canto(p0,c,p2,n=24): return [(1-t)**2*p0+2*(1-t)*t*c+t*t*p2 for t in np.linspace(0,1,n)]
    pts+=canto(qa+[0,-r],qa,qa+d*r*1.1)+canto(qb-d*r*1.1,qb,qb+[0,-r])+[pb]
    return np.array(pts)
def tubo(img,pts,w0,w1):
    seg=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))];n=int(seg[-1])
    s=np.linspace(0,seg[-1],n);x=np.interp(s,seg,pts[:,0]);y=np.interp(s,seg,pts[:,1])
    big=cv2.resize(img,(W*S,H*S),interpolation=cv2.INTER_LINEAR) if False else None
    x0,y0,x1,y1=int(x.min())-30,int(y.min())-30,int(x.max())+30,int(y.max())+30
    reg=cv2.resize(img[y0:y1,x0:x1],None,fx=S,fy=S,interpolation=cv2.INTER_LINEAR)
    for k,(fr,col) in enumerate(((1.0,(96,70,32)),(.86,(150,114,60)),(.6,(188,150,88)),(.3,(222,188,126)))):
        for i in range(n):
            w=(w0+(w1-w0)*i/n)*fr*S/2
            cv2.circle(reg,(int((x[i]-x0-(1-fr)*1.5)*S),int((y[i]-y0-(1-fr)*1.5)*S)),max(1,int(w)),col,-1,cv2.LINE_AA)
    img[y0:y1,x0:x1]=cv2.resize(reg,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA)
g=out.copy()
for c in C:
    sh=np.zeros((H,W),np.float32)
    for a,b in (('L','R'),('B','N')):
        p=caminho(c[a],c[b]);cv2.polylines(sh,[np.int32(p+[-6,5])],False,1.,16)
    g*=(1-.28*cv2.GaussianBlur(sh,(0,0),7))[...,None]
    tubo(g,caminho(c['L'],c['R'],32),14,14)
    tubo(g,caminho(c['B'],c['N'],30),12,16)
k=cv2.GaussianBlur(keep,(0,0),.6)[...,None]/255.
g=g*(1-k)+src*k
Image.fromarray(np.clip(g,0,255).astype(np.uint8)).save(O+'guia_base_x.png')
