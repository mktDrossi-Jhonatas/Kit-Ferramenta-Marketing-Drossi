# 50990 ambiente: desce a poltrona 55 px mantendo a mesinha na frente
import cv2,numpy as np,glob,sys
from descer_amb import descer
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/base_mm30/'
d=glob.glob('W:/2026/Corre*/_site/*/50990 *')[0].replace(chr(92),'/')+'/_novas/'
m=cv2.imread('../ambiente_padrao_50990/masc_amb_suave.png',0).astype(np.float32)/255
def aparador(a):
    # aparador atras da poltrona: duas retas (fundo e frente do tampo) e textura trazida de trechos visiveis, na mesma altura relativa
    H,W=a.shape[:2]; Y,X=np.mgrid[0:H,0:W].astype(np.float32)
    fundo=lambda x:985.3-0.0392*(x-460); borda=lambda x:1005-0.042*(x-522)
    def espelho(x,x0,x1):
        L=x1-x0; t=np.mod(x-x0,2*L); return x0+np.where(t<L,t,2*L-t)
    def amostra(x0,x1,ref):
        sx=espelho(X,x0,x1).astype(np.float32); sy=(Y-ref(X)+ref(sx)).astype(np.float32)
        return cv2.remap(a.astype(np.float32),sx,sy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    tampo=amostra(1330,1420,fundo); face=amostra(1535,1615,borda)
    ganho=np.stack([np.interp(X[0],[520,900,1500],[v,w,1.0]) for v,w in ((0.40,0.76),(0.48,0.82),(0.60,0.88))],-1)[None].astype(np.float32)   # frente mais escura e quente a esquerda
    face=face*ganho; tampo=tampo*np.interp(X[0],[520,900,1400],[0.92,0.96,1.0])[None,:,None]
    t=np.clip(Y-borda(X)+0.5,0,1)[...,None]; tx=tampo*(1-t)+face*t
    zona=(Y>=fundo(X))&(Y<1130)&(X>=500)&(X<=1640)
    return tx,zona
def preparar(a):
    H,W=m.shape; mov=a.copy(); m2=m.copy(); pts=[]
    for x in range(500,800):
        y=np.where(m[:,x]>0.5)[0]
        if not len(y): continue
        r=np.split(y,np.where(np.diff(y)>1)[0]+1)
        if len(r)>=2 and r[-1][0]>1240:                 # ultima parte = estofado abaixo da mesa; a anterior grande = acima
            u,s,e=[q for q in r[:-1] if len(q)>20][-1][-1],r[-1][0],r[-1][-1]
            if s-u<2: continue
            pts+=[(x,u+1),(x,s-1)]
            g=np.arange(u-1,s+2); src=np.clip(s+3+(s+2-g),s+3,e-3)     # completa o estofado escondido pela mesa
            mov[g,x]=a[src,x]; m2[g,x]=1
    pts+=[(201,1262),(202,1254),(202,1270)]
    el=cv2.fitEllipse(np.array(pts,np.float32)); occ=np.zeros((H*4,W*4),np.uint8)
    (cx,cy),(w,h),ang=el
    cv2.ellipse(occ,((cx*4,cy*4),(w*4,h*4),ang),255,-1,cv2.LINE_AA)
    occ=cv2.resize(occ,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    occ*=1-m                                          # o contorno exato da mesa vem do recorte do estofado
    return mov,m2,occ,el
def limpar_pontos(r,occ):
    # pontinhos claros deixados na emenda logo abaixo da mesa
    c=(slice(1262,1345),slice(545,650)); md=cv2.medianBlur(r[c],7)
    k=(cv2.absdiff(r[c],md).max(2)>9)&(cv2.dilate(occ[c],np.ones((3,3),np.uint8))<0.05)
    k=cv2.dilate(k.astype(np.uint8),np.ones((3,3),np.uint8))>0; r[c][k]=md[k]; return r
def fazer(cor,D=55):
    a=cv2.imdecode(np.fromfile(d+cor+'_ambiente_sala_v1.jpg',np.uint8),1)
    mov,m2,occ,el=preparar(a)
    return a,limpar_pontos(descer(a,m,D,1100,movel=mov,m_movel=m2,frente=occ,retalhos=True,movel_reto=aparador,pes=(600,1440,1360,1760)),occ),occ,el
if __name__=='__main__':
    a,r,occ,el=fazer('Bege'); print('elipse da mesa',np.round(el[0]),np.round(el[1]),round(el[2]))
    cv2.imwrite(S+'50990_amb_descida_55.png',r)
    def q(i,t,h):
        i=cv2.resize(i,(int(i.shape[1]*h/i.shape[0]),h),interpolation=cv2.INTER_AREA); f=np.full((h+44,i.shape[1],3),255,np.uint8); f[44:]=i
        cv2.putText(f,t,(12,30),0,0.8,(0,0,0),2,cv2.LINE_AA); return f
    sep=lambda h:np.full((h,8,3),60,np.uint8)
    o=cv2.imdecode(np.fromfile(d+'Bege_ambiente_alongado_v1.jpg',np.uint8),1)
    l=[q(a,'Original',800),q(o,'Na final hoje (esticada)',800),q(r,'Poltrona descida',800)]
    cv2.imwrite(S+'50990_amb_descida_comparar.jpg',np.hstack([l[0],sep(844),l[1],sep(844),l[2]]),[1,94])
    cv2.imwrite(S+'ver_desc.jpg',r[700:1650,250:1550])
