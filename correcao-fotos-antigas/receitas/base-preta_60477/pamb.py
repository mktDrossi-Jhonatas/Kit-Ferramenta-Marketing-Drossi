import glob,os,numpy as np,cv2
from PIL import Image,ImageDraw
S='C:/Users/USER/AppData/Local/Temp/claude/24e6ce73db33f066/58790aa4-2b5c-4086-ac1d-2a88d482fac1/scratchpad/fix/'
R=os.path.expanduser('~/Desktop/Projeto/Kit-Ferramenta-Marketing-Drossi/correcao-fotos-antigas/receitas/')
def lab(i): return cv2.cvtColor(np.float32(i)/255,cv2.COLOR_RGB2LAB)
def rgb(l): return np.clip(cv2.cvtColor(np.float32(l),cv2.COLOR_LAB2RGB),0,1)*255
def caminho(a,b,r=34):
    pa=np.array([a[0],a[1]],float);qa=np.array([a[0],a[2]],float);qb=np.array([b[0],b[2]],float);pb=np.array([b[0],b[1]],float)
    d=(qb-qa)/np.linalg.norm(qb-qa);c=lambda p0,k,p2,n=24:[(1-t)**2*p0+2*(1-t)*t*k+t*t*p2 for t in np.linspace(0,1,n)]
    return np.array([pa]+c(qa+[0,-r],qa,qa+d*r*1.1)+c(qb-d*r*1.1,qb,qb+[0,-r])+[pb])
G={'60464':(R+'ambiente_sala90003_60464/',[dict(L=(643,1519,1702),N=(843,1603,1826),R=(1344,1547,1754),B=(1080,1568,1650))],34,'masc_90003_suave.png'),
   '60504':(R+'ambiente_sala47375_60504/',[dict(L=(297,1431,1597),N=(446,1509,1696),R=(850,1456,1628),B=(665,1480,1542)),dict(L=(1218,1455,1628),N=(1622,1511,1698),R=(1786,1434,1597),B=(1417,1480,1543))],30,'masc_47375_suave.png')}
im=Image.new('RGB',(2420,1640),'white');dr=ImageDraw.Draw(im)
for j,(ref,(p,cs,w,mn)) in enumerate(G.items()):
    i=np.array(Image.open(p+'previas/Bege_ambiente_base-x_v1.jpg').convert('RGB'),np.float32);l=lab(i);H,W=i.shape[:2]
    m=np.array(Image.open(p+mn).convert('L').resize((W,H)),np.float32)/255
    z=np.zeros((H,W),np.uint8)
    for c in cs:
        for a,b in (('L','R'),('B','N')): cv2.polylines(z,[np.int32(caminho(c[a],c[b]))],False,1,w)
    C=np.hypot(l[...,1],l[...,2])
    a=np.clip((C-19)/8,0,1)*(z>0)*(m<.3)
    core=cv2.morphologyEx((a>.5).astype(np.uint8),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11)))
    core=cv2.morphologyEx(core,cv2.MORPH_OPEN,np.ones((5,5),np.uint8));a=cv2.GaussianBlur(core.astype(np.float32),(0,0),.9)*(1-m)
    q=np.percentile(l[...,0][core>0],[2,50,98]);x=np.interp(l[...,0],q,[6,15,38])
    o=i*(1-a[...,None])+rgb(np.stack([x,0*x+.2,0*x+.8],-1))*a[...,None]
    o=Image.fromarray(np.uint8(np.clip(o,0,255)));o.save(S+f'pamb_{ref}.png')
    im.paste(o.resize((800,800),Image.LANCZOS),(0,j*820+20));
    bx=[(560,1440,1420,1880)] if ref=='60464' else [(250,1400,900,1740),(1160,1400,1840,1740)]
    for k,b in enumerate(bx):
        c=o.crop(b);r=800/c.width;im.paste(c.resize((800,int(c.height*r)),Image.LANCZOS),(810+k*805,j*820+20))
    dr.text((5,j*820+4),ref+' ambiente Bege com base preta (teste bruto)',fill='black')
im.save(S+'pamb.png')
