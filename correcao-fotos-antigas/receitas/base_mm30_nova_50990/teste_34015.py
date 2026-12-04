# 34015 ambiente (puff): desce o puff (com a manta) sem esticar
import cv2,numpy as np,glob
from descer_amb import descer
from contorno_px import encostar
import sys
D=int(sys.argv[1]) if len(sys.argv)>1 else 40
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/base_mm30/'
d=glob.glob('W:/2026/Corre*/_site/*/34015 *')[0].replace(chr(92),'/')+'/_novas/'
a=cv2.imdecode(np.fromfile(d+'Bege_ambiente_runky8lq5_1_v1.png',np.uint8),1); H,W=a.shape[:2]
P=[(235,300),(245,255),(300,215),(420,193),(600,184),(700,165),(800,155),(795,110),(830,80),(900,68),(1000,70),(1120,66),(1200,80),(1300,105),(1400,135),(1450,165),(1500,200),(1535,230),(1550,258),(1590,290),(1606,320),(1606,575),(1590,610),(1560,626),(1450,642),(1300,662),(1100,697),(1050,716),(900,724),(800,752),(760,752),(720,735),(650,706),(560,673),(450,636),(330,596),(260,556),(236,500),(230,400)]
p=np.array([(x/2+700,y/2+900) for x,y in P]); m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round(p*16).astype(np.int32)],255,cv2.LINE_8,4)
g=np.full((H,W),cv2.GC_BGD,np.uint8); g[cv2.dilate(m,np.ones((15,15),np.uint8))>0]=cv2.GC_PR_BGD; g[m>0]=cv2.GC_PR_FGD; g[cv2.erode(m,np.ones((15,15),np.uint8))>0]=cv2.GC_FGD
c=(slice(860,1340),slice(660,1600)); gc=g[c].copy(); cv2.grabCut(a[c],gc,None,np.zeros((1,65)),np.zeros((1,65)),5,cv2.GC_INIT_WITH_MASK)
r=np.zeros((H,W),np.uint8); r[c]=np.where((gc==1)|(gc==3),255,0); r=cv2.morphologyEx(r,cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); r=cv2.morphologyEx(r,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
G=4; gg=cv2.resize(cv2.GaussianBlur(r.astype(np.float32)/255,(0,0),1.8),None,fx=G,fy=G,interpolation=cv2.INTER_CUBIC)
al=cv2.GaussianBlur(cv2.resize(((gg>0.5)*255).astype(np.uint8),(W,H),interpolation=cv2.INTER_AREA),(0,0),0.6).astype(np.float32)/255
al=encostar(a,al); cv2.imwrite('m_34015_amb_suave.png',np.round(al*255).astype(np.uint8))
o=a.copy(); cs,_=cv2.findContours((al>0.5).astype(np.uint8),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE); cv2.drawContours(o,cs,-1,(0,255,0),1)
cv2.imwrite(S+'puff_contorno.jpg',cv2.resize(o[880:1340,680:1580],None,fx=2,fy=2))
res=descer(a,al,D,1200,retalhos=True,pes=(900,1240,1500,1440))
def cortina(res):   # atras da manta a cortina tem dobras verticais: continua cada coluna espelhando o trecho de cima
    tir=cv2.dilate((al>0.02).astype(np.uint8),np.ones((9,9),np.uint8))>0; novo=cv2.warpAffine(al,np.float32([[1,0,0],[0,1,D]]),(W,H))
    for x in range(1340,1480):
        ys=np.where(tir[900:1100,x])[0]
        if not len(ys): continue
        t=900+ys[0]
        for y in range(t,min(t+D+12,1075)):
            if novo[y,x]<0.995:
                w=min(1.0,(x-1340)/12,(1480-x)/12)
                res[y,x]=np.clip((res[y,x]*(1-w*(1-novo[y,x]))+a[2*t-y-1,x]*w*(1-novo[y,x])),0,255)
    return res
res=cortina(res)
cv2.imwrite(S+'34015_amb_descido%s.png'%('' if D==40 else '_%d'%D),res); cv2.imwrite(S+'ver_desc.jpg',cv2.resize(res[850:1700,600:1650],None,fx=1.4,fy=1.4))
def q(i,t,h):
    i=cv2.resize(i,(int(i.shape[1]*h/i.shape[0]),h),interpolation=cv2.INTER_AREA); f=np.full((h+44,i.shape[1],3),255,np.uint8); f[44:]=i
    cv2.putText(f,t,(12,30),0,0.8,(0,0,0),2,cv2.LINE_AA); return f
cv2.imwrite(S+'34015_amb_comparar.jpg',np.hstack([q(a,'Atual',800),np.full((844,8,3),60,np.uint8),q(res,'Puff abaixado',800)]),[1,94])
