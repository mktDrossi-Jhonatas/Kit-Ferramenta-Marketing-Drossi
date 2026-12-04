# Guia para a troca de base no ambiente: apaga a base preta da sala aprovada da 90003 e desenha o X dourado na geometria certa. Local.
import glob,numpy as np,cv2
from PIL import Image
O='C:/Users/USER/AppData/Local/Temp/claude/24e6ce73db33f066/58790aa4-2b5c-4086-ac1d-2a88d482fac1/scratchpad/fix/'
f=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/90003 *')[0]+'/_novas/Grafite_ambiente_sala_v1.jpg'
src=np.array(Image.open(f).convert('RGB'));H,W=src.shape[:2]
# poltrona unica da 90003: L esquerda, N perto, R direita, B tras (x, topo, piso)
c=dict(L=(643,1519,1702),N=(843,1603,1826),R=(1344,1547,1754),B=(1080,1568,1650))
E=[(625,1510),(632,1513),(830,1605),(900,1598),(1000,1582),(1210,1559),(1355,1547),(1363,1542)]
keep=np.zeros((H,W),np.uint8);er=np.zeros((H,W),np.uint8)
cv2.fillPoly(keep,[np.int32([(E[0][0],1250)]+E+[(E[-1][0],1250)])],255)
for pl in ([(628,1508),(832,1603),(1360,1544),(1360,1582),(836,1642),(626,1544)],
           [(645,1530),(696,1550),(676,1712),(632,1712)],[(820,1625),(880,1622),(872,1842),(822,1842)],
           [(1290,1570),(1348,1566),(1348,1764),(1302,1764)],[(1054,1600),(1100,1596),(1094,1660),(1054,1660)]):
    cv2.fillPoly(er,[np.int32(pl)],255)
er=cv2.dilate(er,np.ones((9,9),np.uint8));er[keep>0]=0
# o preenchimento vem so do tapete/piso: o tecido logo acima da borda tambem entra na area apagada (depois ele volta por cima)
er2=er.copy();er2[(keep>0)&(np.arange(H)[:,None]>1380)]=255
out=cv2.inpaint(src,er2,9,cv2.INPAINT_TELEA).astype(np.float32)
# textura real do tapete: alta frequencia copiada de uma faixa limpa do proprio tapete
hf=src.astype(np.float32)-cv2.GaussianBlur(src.astype(np.float32),(0,0),5)
hf[cv2.dilate(er2,np.ones((15,15),np.uint8))>0]=0;hf=np.roll(hf,(-96,70),(0,1))
out=cv2.GaussianBlur(out,(0,0),4)*(er2>0)[...,None]+out*(er2==0)[...,None]+hf*(er2>0)[...,None]*(np.arange(H)>1545)[:,None,None]
Image.fromarray(np.clip(out,0,255).astype(np.uint8)).save(O+'sala90003_sem_base.png')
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
sh=np.zeros((H,W),np.float32)
for a_,b_ in (('L','R'),('B','N')): cv2.polylines(sh,[np.int32(caminho(c[a_],c[b_])+[-6,6])],False,1.,20)
g*=(1-.25*cv2.GaussianBlur(sh,(0,0),8))[...,None]
tubo(g,caminho(c['L'],c['R'],40),17,17)
tubo(g,caminho(c['B'],c['N'],38),15,20)
k=cv2.GaussianBlur(keep,(0,0),.6)[...,None]/255.
g=g*(1-k)+src*k
Image.fromarray(np.clip(g,0,255).astype(np.uint8)).save(O+'guia90003_base_x.png')
