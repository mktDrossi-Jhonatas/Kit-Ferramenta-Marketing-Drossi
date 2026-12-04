# 60477: base X preta redesenhada em vetor sobre as fotos aprovadas da 60464. Local, sem credito. uso: preto3.py Bege [Azul-Marinho ...]
import glob,os,sys,numpy as np,cv2
from PIL import Image,ImageDraw
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
O='C:/Users/USER/AppData/Local/Temp/claude/24e6ce73db33f066/58790aa4-2b5c-4086-ac1d-2a88d482fac1/scratchpad/fix/'
W_='W:/2026/Dmov/Corre*Fotos/Marisa/'
D=glob.glob(W_+'60464 *')[0]+'/_novas/'
R=os.path.expanduser('~/Desktop/Projeto/Kit-Ferramenta-Marketing-Drossi/correcao-fotos-antigas/receitas/recolor_estudio_basex_60504/')
N=2048
ler=lambda p:np.array(Image.open(p).convert('RGB'),np.float32)
lab=lambda i:cv2.cvtColor(np.float32(i)/255,cv2.COLOR_RGB2LAB)
mk=lambda p:np.array(Image.open(p).convert('L').resize((N,N)),np.float32)/255
M={'frente45':mk(R+'m_frente45_suave.png'),'costas45':mk(R+'m_costas45_suave.png')}
yy,xx=np.mgrid[0:N,0:N]
V=lambda *a:np.array(a,float)
bez=lambda p,n=90:np.array([(1-t)**3*p[0]+3*(1-t)**2*t*p[1]+3*(1-t)*t*t*p[2]+t**3*p[3] for t in np.linspace(0,1,n)])
def canto(p0,k,p3,f=.60): return bez([p0,p0+(k-p0)*f,p3+(k-p3)*f,p3])
def reta(a,b,n=200): return np.linspace(a,b,n)
def liga(*ps):
    c=np.vstack([p if i==0 else p[1:] for i,p in enumerate(ps)])
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];u=np.arange(0,s[-1],.7)
    c=np.stack([np.interp(u,s,c[:,0]),np.interp(u,s,c[:,1])],1)
    for _ in range(80):
        k=c.copy();k[1:-1]=(c[:-2]+2*c[1:-1]+c[2:])/4;c=k
    return c
# ---- geometria medida nas fotos (centro e largura dos tubos) ----
def geo(t):
    if t=='frente45':
        le=lambda y:374.5+.0488*(y-1280);ba=lambda x:1598-.1256*(x-860);ri=lambda y:1688.5-.0425*(y-1160);pe=lambda y:1328.5-.0172*(y-1480);di=lambda y:924.5+.8013*(y-1400)
        u1=liga(reta(V(le(1215),1215),V(le(1545),1545)),canto(V(le(1545),1545),V(392,ba(392)+1),V(490,ba(490))),reta(V(490,ba(490)),V(1580,ba(1580))),canto(V(1580,ba(1580)),V(1674.6,ba(1674.6)),V(ri(1432),1432)),reta(V(ri(1432),1432),V(ri(1080),1080)))
        w1=[(0,33.5),(.42,33),(.55,32),(1,30.5)]
        y0=1572;a=reta(V(di(1335),1335),V(di(y0),y0));d=V(.8013,1);d/=np.linalg.norm(d)
        F0=V(di(1786),1786);F1=V(pe(1788),1788)
        b=liga(reta(V(di(y0-6),y0-6),F0),bez([F0,F0+d*98,F1+V(0,112),F1]),reta(F1,V(pe(1425),1425)))
        return u1,w1,liga(a),[(0,26),(1,30.5)],b,[(0,30.5),(.33,36.5),(.5,38),(1,38.5)],24
    le=lambda y:231+.0403*(y-1120);ri=lambda y:1817-.0306*(y-1160);pe=lambda y:879+.0112*(y-1360);di=lambda y:np.interp(y,[1432,1598,1780],[1085.5,1011.5,932.5])
    bx=[300,460,660,860,1060,1260,1460,1660,1760];by=[1576.6,1580.5,1585.2,1589.8,1595,1602,1610,1618.8,1623.2]
    ba=lambda x:np.interp(x,bx,by)
    meio=np.array([V(x,ba(x)) for x in np.linspace(335,1712,400)])
    u1=liga(reta(V(le(1060),1060),V(le(1488),1488)),canto(V(le(1488),1488),V(249.6,1575.4),V(335,ba(335))),meio,canto(V(1712,ba(1712)),V(1803,1625.2),V(ri(1545),1545)),reta(V(ri(1545),1545),V(ri(1110),1110)))
    w1=[(0,32),(1,32.5)]
    d=V(-.443,1);d/=np.linalg.norm(d);A1=V(1096.9,1338);J=V(1088.6,1425);y0=1592
    a=liga(reta(V(1096.6,1262),A1),bez([A1,A1+V(.2,48),J-d*44,J]),np.array([V(di(y) if y>1432 else 1085.5+(1432-y)*.446,y) for y in np.linspace(1425,y0,160)]))
    F0=V(di(1778),1778);F1=V(883.0,1764)
    b=liga(np.array([V(di(y),y) for y in np.linspace(y0-6,1778,160)]),bez([F0,F0+d*106,F1+V(2.6,148),F1]),reta(F1,V(pe(1318),1318)))
    return u1,w1,a,[(0,27.4),(.5,27.6),(1,32)],b,[(0,32),(.3,38.5),(.5,40),(1,39.5)],24
S=4
def perfil(n=40):
    s=(np.arange(n)+.5)/n-.5
    return s,12+17*np.exp(-((s+.13)/.17)**2)+8*np.exp(-((s-.35)/.08)**2)-4*np.exp(-((s-.1)/.12)**2)
def desenha(c,ws,esc):
    u=np.linspace(0,1,len(c));w=np.interp(u,*zip(*ws));T=np.gradient(c,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]
    n=np.stack([T[:,1],-T[:,0]],1);s,L=perfil();nb=len(s);off=np.linspace(-.5,.5,nb+1)
    x0,y0=np.int32(c.min(0))-40;x1,y1=np.int32(c.max(0))+40
    im=np.zeros(((y1-y0)*S,(x1-x0)*S),np.float32);cv=np.zeros(im.shape,np.uint8)
    dot=np.array([v@np.array([-.75,-.66]) for v in n]);mx=1/(1+np.exp(dot*14));mx=np.convolve(np.pad(mx,60,'edge'),np.ones(121)/121,'valid')
    for i in range(len(c)-1):
        j=min(i+2,len(c)-1)
        # luz vem da esquerda/alto: o lado do brilho segue a direcao do tubo
        # barras no chao: brilho em cima e mais escuras
        hor=abs(T[i][0]);k=esc*(1-.22*hor)
        pa=c[i]+n[i]*off[:,None]*w[i];pb=c[j]+n[j]*off[:,None]*w[j]
        LL=L*mx[i]+L[::-1]*(1-mx[i])
        for b in range(nb):
            q=np.int32(np.round((np.array([pa[b],pa[b+1],pb[b+1],pb[b]])-[x0,y0])*S*16))
            cv2.fillConvexPoly(im,q,float(LL[b]*k),shift=4);cv2.fillConvexPoly(cv,q,255,shift=4)
    dim=(int(x1-x0),int(y1-y0));a=cv2.resize(cv,dim,interpolation=cv2.INTER_AREA).astype(np.float32)/255
    l=cv2.resize(im*(cv>0),dim,interpolation=cv2.INTER_AREA)/np.maximum(a,1e-3)
    l=cv2.GaussianBlur(l*a,(0,0),.8)/np.maximum(cv2.GaussianBlur(a,(0,0),.8),1e-3);a=cv2.GaussianBlur(a,(0,0),.55)
    A=np.zeros((N,N),np.float32);Lm=np.full((N,N),14,np.float32)
    X0,Y0,X1,Y1=max(x0,0),max(y0,0),min(x1,N),min(y1,N)
    A[Y0:Y1,X0:X1]=a[Y0-y0:Y1-y0,X0-x0:X1-x0];Lm[Y0:Y1,X0:X1]=np.where(a>.004,l,14)[Y0-y0:Y1-y0,X0-x0:X1-x0]
    return A,Lm
def molde(t):
    u1,w1,a,wa,b,wb,fd=geo(t)
    P=[desenha(a,wa,.86),desenha(u1,w1,1.),desenha(b,wb,1.)]
    A=np.zeros((N,N),np.float32);L=np.full((N,N),14,np.float32)
    for k,(al,l) in enumerate(P):
        if k==2:   # a metade da frente nasce dentro da barra: entra suave
            e=b[0];T=(b[30]-b[0]);T/=np.linalg.norm(T);s=(xx-e[0])*T[0]+(yy-e[1])*T[1];r=np.hypot(xx-e[0],yy-e[1])
            al=np.where(r<60,al*np.clip((s-2)/fd*1.6,0,1),al)
        if k>0:    # sombra de contato sobre o que esta atras
            sh=cv2.GaussianBlur(al,(0,0),3.5)*(1-al)*.45;L=L*(1-sh*(A>.5))
        L=L*(1-al)+l*al;A=np.maximum(A,al)
    return A,L
def matte(i,t):
    l=lab(i);return np.float32(np.clip((l[...,2]-13.5)/7,0,1)*(yy>1040)*(l[...,0]<90))
def aplica(img,t,AL,bruto):
    A,L=AL;m=M[t];tec=(m>.5)
    own=matte(img,t);own=cv2.morphologyEx(own,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))
    # perto do estofado, quem decide e a propria foto (nao invade o tecido nem deixa vao)
    perto=cv2.dilate(tec.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(31,31)))>0
    p=cv2.GaussianBlur(perto.astype(np.float32),(0,0),2)
    l_=lab(img);C_=np.hypot(l_[...,1],l_[...,2]);bgm=((C_<6.2)&(l_[...,0]>74)&(m<.45)).astype(np.float32);bgm=cv2.medianBlur(np.uint8(bgm*255),5).astype(np.float32)/255
    lim=np.maximum(cv2.dilate(own,np.ones((1,13),np.uint8)),cv2.dilate(bgm,np.ones((3,3),np.uint8)));lim=np.clip(cv2.GaussianBlur(lim,(0,0),.6)*1.2,0,1)
    # so o topo (tecido) limita; para os lados vale o tubo novo
    cima=cv2.GaussianBlur(tec.astype(np.float32),(0,0),1)
    a=np.where(perto,np.minimum(A,np.maximum(lim,1-np.clip(cv2.dilate(cima,np.ones((13,13)))*1.3,0,1))),A)*(1-np.clip((m-.6)/.35,0,1)*(1-own))
    # ---- piso limpo: membrana ----
    velho=np.maximum(bruto,own*(~cv2.erode(tec.astype(np.uint8),np.ones((5,5))).astype(bool)))>.06
    z=cv2.dilate(velho.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(23,23)))>0
    z|=cv2.dilate(velho.astype(np.uint8),np.ones((1,1)))>0
    z|=(np.roll(z,14,0))&(yy>1480)                      # faixa de sombra/halo logo abaixo das barras
    bloq=cv2.dilate((m>.04).astype(np.uint8),np.ones((5,5)))>0
    z&=~bloq;z&=(yy>1080)
    ids=-np.ones((N,N),int);ids[z]=np.arange(z.sum());py,px=np.nonzero(z)
    sb=cv2.GaussianBlur(img,(0,0),2.5);ok_=(~bloq).astype(np.float32)
    sb=cv2.GaussianBlur(img*ok_[...,None],(0,0),2.5)/np.maximum(cv2.GaussianBlur(ok_,(0,0),2.5),1e-3)[...,None]
    dg=np.zeros(len(py));rhs=np.zeros((len(py),3));I=[];J=[]
    for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
        qy,qx=py+dy,px+dx;ok=~bloq[qy,qx];dg+=ok;k=ok&z[qy,qx];I.append(np.nonzero(k)[0]);J.append(ids[qy[k],qx[k]]);f=ok&~z[qy,qx];rhs[f]+=sb[qy[f],qx[f]]
    I=np.concatenate(I+[np.arange(len(py))]);v=np.r_[-np.ones(len(I)-len(py)),np.maximum(dg,1)];J=np.concatenate(J+[np.arange(len(py))])
    Lp=coo_matrix((v,(I,J)),shape=(len(py),)*2).tocsc()
    base=img.copy();g=cv2.GaussianBlur(np.random.default_rng(3).normal(0,2.6,(N,N)).astype(np.float32),(0,0),.7)
    base[py,px]=np.stack([spsolve(Lp,rhs[:,k]) for k in range(3)],1)+g[py,px][:,None]
    # junto ao tecido (faixa bloqueada com dourado): cor de fundo mais proxima
    f=(bloq&(m<.5)&((own>.05)|(cv2.dilate((own>.05).astype(np.uint8),np.ones((9,9)))>0)&(np.hypot(lab(img)[...,1],lab(img)[...,2])>6.2)&(lab(img)[...,2]>0)&(m<.06)));
    fb=(~bloq&~velho).astype(np.float32)
    viz=cv2.GaussianBlur(img*fb[...,None],(0,0),9)/np.maximum(cv2.GaussianBlur(fb,(0,0),9),1e-3)[...,None]
    base=np.where(f[...,None],viz,base)
    # reflexo dourado no piso
    l=lab(np.clip(base,0,255));an=cv2.GaussianBlur((cv2.dilate(velho.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(71,71)))>0).astype(np.float32),(0,0),16)*(1-np.clip(cv2.GaussianBlur((m>.1).astype(np.float32),(0,0),2),0,1))*(yy>1080)
    for k in (1,2): l[...,k]*=1-.85*an
    base=np.clip(cv2.cvtColor(l,cv2.COLOR_LAB2RGB),0,1)*255*(an>0)[...,None]+base*(an<=0)[...,None]
    # sombra de contato das barras no piso
    baixo=A*(yy>1480);sm=cv2.GaussianBlur(np.roll(baixo,(10,-3),(0,1)),(0,0),7)*.30+cv2.GaussianBlur(np.roll(baixo,(16,-8),(0,1)),(0,0),18)*.16
    base=base*(1-(sm*(1-a)*(m<.05))[...,None])
    pr=np.clip(cv2.cvtColor(np.stack([L,0*L+.2,0*L+.4],-1).astype(np.float32),cv2.COLOR_LAB2RGB),0,1)*255+(g*.35)[...,None]
    return base*(1-a[...,None])+pr*a[...,None]
if __name__=='__main__':
    AL={t:molde(t) for t in M}
    br={t:np.load(O+f'bruto_{t}.npy') for t in M}
    for c in (sys.argv[1:] or ['Bege']):
        for t in M:
            f=D+({'frente45':'Bege_frente45_base-corrigida_v3.png','costas45':'Bege_costas45v2_2k_LiGokw_v3.png'}[t] if c=='Bege' else f'{c}_{t}_base-corrigida_v3.jpg')
            Image.fromarray(np.uint8(np.clip(aplica(ler(f),t,AL[t],br[t])+.5,0,255))).save(O+f'p3_{c}_{t}.png')
        s=glob.glob(W_+'60477 *')[0]+'/Bege/'
        im=Image.new('RGB',(2800,2160),'white');d=ImageDraw.Draw(im)
        def put(i,x,y,t,bx=None,w=690,h=690):
            i=i.crop(bx) if bx else i;r=min(w/i.width,h/i.height);im.paste(i.resize((int(i.width*r),int(i.height*r)),Image.LANCZOS),(x,y+22));d.text((x+4,y+5),t,fill='black')
        F=Image.open(O+f'p3_{c}_frente45.png');C_=Image.open(O+f'p3_{c}_costas45.png')
        for k,(i,t) in enumerate(((Image.open(s+'foto_02.jpg').convert('RGB'),'SITE 60477 frente'),(F,c+' frente'),(Image.open(s+'foto_07.jpg').convert('RGB'),'SITE 60477 costas'),(C_,c+' costas'))): put(i,k*700,0,t)
        for k,(i_,bx,t) in enumerate(((F,(230,1180,900,1750),'frente esq'),(F,(760,1300,1430,1970),'frente centro'),(F,(1180,1080,1800,1700),'frente dir'),(C_,(170,1040,740,1680),'costas esq'),(C_,(780,1260,1200,1920),'costas centro'),(C_,(1450,1080,1900,1680),'costas dir'),(C_,(200,1480,900,1680),'barra esq'),(C_,(1000,1500,1860,1680),'barra dir'))): put(i_,k%4*700,720+k//4*720,t,bx)
        im.save(O+f'60477_v3_{c}.png')
        q=Image.new('RGB',(2000,1400),'white')
        for k,(i_,bx) in enumerate(((F,(340,1220,420,1300)),(F,(870,1330,950,1410)),(F,(1295,1430,1375,1510)),(F,(1640,1110,1720,1190)),(C_,(200,1070,280,1150)),(C_,(845,1310,925,1390)),(C_,(1060,1260,1140,1340)),(C_,(1780,1120,1860,1200)))): q.paste(i_.crop(bx).resize((495,495),Image.LANCZOS),(k%4*500,k//4*500))
        q.save(O+f'60477_topos_{c}.png')
