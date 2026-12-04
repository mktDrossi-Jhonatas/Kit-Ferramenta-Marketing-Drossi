# 125330 ambiente (2 poltronas): camadas fundo -> poltrona de tras -> mesinha -> poltrona da frente; descidas sem esticar
import cv2,numpy as np,glob
from preencher import preencher
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/base_mm30/'
d=glob.glob('W:/2026/Corre*/_site/*/125330 *')[0].replace(chr(92),'/')+'/_novas/'
a=cv2.imdecode(np.fromfile(d+'Bege_ambiente_runKyS7B9_1_v1.png',np.uint8),1); H,W=a.shape[:2]; af=a.astype(np.float32)
m=(cv2.imread('m_125330_amb.png',0)>127).astype(np.uint8)*255
def poli(p,v=255,img=None):
    o=np.zeros((H,W),np.uint8) if img is None else img
    cv2.fillPoly(o,[np.round(np.array(p,float)*16).astype(np.int32)],v,cv2.LINE_8,4); return o
b1=[(142,1405),(150,1418),(215,1436),(280,1453),(318,1464),(368,1483),(407,1488),(442,1495),(465,1504),(476,1511),(495,1510),(507,1503),(536,1500),(568,1487),(607,1478),(649,1471),(703,1457),(761,1441),(826,1426),(865,1416),(895,1407),(909,1401),(913,1378)]
b2=[(1021,1218),(1026,1284),(1051,1294),(1089,1303),(1147,1313),(1199,1325),(1237,1317),(1282,1302),(1320,1295),(1370,1284),(1420,1272),(1458,1259),(1474,1255),(1483,1238)]
# poltrona da frente
P1=poli([(90,880),(560,880),(580,1045),(700,1054),(800,1064),(870,1073),(913,1092),(918,1380),(920,1430),(100,1530)])
m1=cv2.bitwise_and(m,P1); m1[1330:,:925]=0
poli([(135,1325),(913,1325)]+b1[::-1]+[(137,1330)],255,m1)
# poltrona de tras
m2=cv2.bitwise_and(m,cv2.bitwise_not(P1)); m2[:, :820]=0; m2[:, 1505:]=0; m2[1228:, :1495]=0
poli([(1021,1218),(1100,1195),(1483,1215)]+b2[::-1],255,m2)
# topo do braco direito da poltrona da frente: contorno tracado na foto
arco=[(574,1045),(600,1052),(620,1057),(660,1063),(700,1067),(740,1070),(781,1072),(841,1076),(865,1078),(881,1081),(897,1085),(908,1090),(914,1096),(917,1105),(918,1130)]
m1[:1250,590:925]=0
poli([(590,1056)]+[p for p in arco if p[0]>590]+[(918,1250),(590,1250)],255,m1)
def maior(x):
    x=cv2.morphologyEx(x,cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); n,lb,st,_=cv2.connectedComponentsWithStats((x>127).astype(np.uint8))
    return np.where(lb==1+st[1:,4].argmax(),255,0).astype(np.uint8)
m1,m2=maior(m1),maior(m2)
def suave(x):
    S_=4; g=cv2.resize(cv2.GaussianBlur(x.astype(np.float32)/255,(0,0),2.2),None,fx=S_,fy=S_,interpolation=cv2.INTER_CUBIC)
    return cv2.GaussianBlur(cv2.resize(((g>0.5)*255).astype(np.uint8),(W,H),interpolation=cv2.INTER_AREA),(0,0),0.6).astype(np.float32)/255
from contorno_px import encostar
a1,a2=encostar(a,suave(m1)),encostar(a,suave(m2))
# mesinha (caneca, livro, tampo, pe): o que nao e estofado dentro do contorno dela
Pt=poli([(930,1062),(1040,1062),(1042,1108),(1078,1118),(1112,1150),(1114,1175),(1100,1195),(1060,1208),(1022,1216),(1035,1420),(920,1420),(920,1100),(930,1095)])
mesa=cv2.GaussianBlur((Pt>0).astype(np.float32),(0,0),0.7)*(1-np.clip(cv2.dilate(a1,np.ones((5,5),np.uint8)),0,1))*(1-a2)
# completa a poltrona de tras onde a mesinha e a poltrona da frente a escondem
Pc=poli([(840,1020),(920,1030),(1060,1050),(1130,1080),(1150,1210),(1100,1225),(1026,1270),(1021,1215),(915,1165),(842,1150)])
falta=(Pc>0)&(a2<0.99)
cheio=cv2.inpaint(a,((cv2.dilate(falta.astype(np.uint8),np.ones((5,5),np.uint8))>0)&((a2<0.99))).astype(np.uint8)*255,7,cv2.INPAINT_NS)
a2c=np.maximum(a2,cv2.GaussianBlur(falta.astype(np.float32),(0,0),0.8)*(Pc>0))
fonte2=np.where(falta[...,None],cheio,a)
for x in range(838,916):                          # braco escondido atras da poltrona da frente: continua o couro de cima
    y=np.where(falta[:,x])[0]; y=y[y>1040]
    if not len(y): continue
    ini=y.min()
    for yy in y:
        src=ini-3-((yy-ini)%36); fonte2[yy,x]=a[src,x]
# fundo
velho=(a1>0.02)|(a2>0.02); tirar=cv2.dilate(velho.astype(np.uint8),np.ones((7,7),np.uint8))>0
for k in range(1,9): tirar[:-k]|=velho[k:]
tirar&=~(mesa>0.5)
def mv(x,D): return cv2.warpAffine(x,np.float32([[1,0,0],[0,1,D]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
D1,D2=55,42
n1,n2=mv(a1,D1),mv(a2c,D2)
vis=tirar&(n1<0.995)&(n2<0.995)&(mesa<0.5)
vis=(cv2.dilate(vis.astype(np.uint8),np.ones((3,3),np.uint8))>0)&tirar&(mesa<0.5)
y,x=np.where(vis); c=(slice(max(y.min()-180,0),min(y.max()+180,H)),slice(max(x.min()-180,0),min(x.max()+180,W)))
pr,it=preencher(a[c],vis[c],(tirar&~vis)[c]); print('retalhos',it,int(vis.sum()))
res=af.copy(); sub=res[c]; sub[vis[c]]=pr[vis[c]]
# peitoril entre as poltronas: refeito pela geometria (cortina vertical, tampo e parede acompanhando a mesma reta)
Y,X=np.mgrid[0:H,0:W].astype(np.float32); reta=lambda x:1045-0.137*(x-628)
def esp(x,x0,x1):
    L=x1-x0; t=np.mod(x-x0,2*L); return x0+np.where(t<L,t,2*L-t)
v=Y-reta(X)
def amostra(x0,x1,vv):
    sx=esp(X,x0,x1).astype(np.float32); return cv2.remap(af,sx,(reta(sx)+vv).astype(np.float32),cv2.INTER_LINEAR)
def perfil(x0,x1,vs):      # cor tipica de cada altura abaixo da reta, medida em trecho livre da foto
    xs=np.arange(x0,x1)
    return np.array([np.median([a[int(round(reta(x)+d_)),x] for x in xs],0) for d_ in vs],np.float32)
vt=np.arange(-2,23); pt=perfil(700,740,vt); vp=np.arange(26,35); pp=perfil(745,790,vp)
ruido=cv2.GaussianBlur(np.random.default_rng(7).normal(0,1.6,(H,W)).astype(np.float32),(0,0),0.7)[...,None]
tampo=np.stack([np.interp(v,vt,pt[:,k]) for k in range(3)],-1).astype(np.float32)
cp=pp.mean(0); grad=np.clip((v-23)/60,0,1)[...,None]
parede=cp*(1-0.05*grad)
t=np.clip((v-20)/4,0,1)[...,None]
geo=tampo*(1-t)+parede*t+ruido
cort=cv2.remap(af,X,esp(Y,1000,1030).astype(np.float32),cv2.INTER_LINEAR)
w=np.clip((X-621)/5,0,1)[...,None]; geo=cort*(1-w)+geo*w
zona=vis&(X>=590)&(X<=880)&(v>=-1)&(Y<=1190); res[zona]=geo[zona]
res=res*(1-n2[...,None])+mv(fonte2.astype(np.float32),D2)*n2[...,None]
res=res*(1-mesa[...,None])+af*mesa[...,None]
# fresta entre a poltrona da frente e a mesinha: espelha a propria mesinha/livro
esq=cv2.remap(af,(2*924-X).astype(np.float32),Y,cv2.INTER_LINEAR)
fr=(X>=905)&(X<924)&(Y>=1216)&(Y<=1420)&(n1<0.99); res[fr]=esq[fr]
res=res*(1-n1[...,None])+mv(af,D1)*n1[...,None]
# sombra do assento sobre os pes
lab=cv2.cvtColor(af/255,cv2.COLOR_BGR2LAB); mad=((np.hypot(lab[...,1],lab[...,2])>20)&(lab[...,0]<50)&(~tirar)&(mesa<0.02)).astype(np.uint8)
cx=np.zeros_like(mad); cx[1450:1750,220:850]=1; cx[1270:1500,1040:1450]=1; mad&=cx
mad=cv2.GaussianBlur(mad.astype(np.float32),(0,0),1)
uniao=np.maximum(n1,n2); sombra=cv2.GaussianBlur(mv(uniao,20),(0,0),11)
res=res*(1-0.45*sombra*mad*(1-uniao))[...,None]
res=np.clip(res+0.5,0,255).astype(np.uint8); cv2.imwrite(S+'125330_amb_descida.png',res)
cv2.imwrite(S+'ver_m.jpg',np.dstack([a1*255,a2c*255,mesa*255]).astype(np.uint8)[850:1550,80:1550])
def q(i,t,h):
    i=cv2.resize(i,(int(i.shape[1]*h/i.shape[0]),h),interpolation=cv2.INTER_AREA); f=np.full((h+44,i.shape[1],3),255,np.uint8); f[44:]=i
    cv2.putText(f,t,(12,30),0,0.8,(0,0,0),2,cv2.LINE_AA); return f
cv2.imwrite(S+'125330_amb_comparar.jpg',np.hstack([q(a,'Atual',800),np.full((844,8,3),60,np.uint8),q(res,'Poltronas descidas',800)]),[1,94])
cv2.imwrite(S+'ver_desc.jpg',res[780:1700,60:1560])
