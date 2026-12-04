# 125330 ambiente: SOBE so os pes para tras do assento (estofado, mesinha e janela ficam identicos). uso: python subir_pes.py [cor]
import cv2,numpy as np,glob,sys
from preencher import preencher
from piso import piso,direcao
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/base_mm30/'
d=glob.glob('W:/2026/Corre*/_site/*/125330 *')[0].replace(chr(92),'/')+'/_novas/'
COR=sys.argv[1] if len(sys.argv)>1 else 'Bege'
ARQ={'Bege':'Bege_ambiente_runKyS7B9_1_v1.png','Verde':'Verde_ambiente_flow2img_85uqkX_v1.png','Whisky':'Whisky_ambiente_flow2img_XHfQj2_v1.png'}[COR]
orig=cv2.imdecode(np.fromfile(d+ARQ,np.uint8),1); a=cv2.resize(orig,(2048,2048),interpolation=cv2.INTER_CUBIC) if orig.shape[0]!=2048 else orig; H,W=a.shape[:2]
def pts(l,esc,ox,oy): return [(x/esc+ox,y/esc+oy) for x,y in l]
def poli(p):
    o=np.zeros((H,W),np.uint8); cv2.fillPoly(o,[np.round(np.array(p,float)*16).astype(np.int32)],255,cv2.LINE_8,4); return o
F=lambda l:pts(l,3,220,1360); T=lambda l:pts(l,4,960,1200)
cadeiras=[
 dict(D=55,
  pecas=[F([(68,972),(110,935),(580,390),(720,425),(800,445),(870,425),(870,462),(780,466),(720,487),(660,527),(560,627),(228,972),(205,983),(78,982)]),
         F([(862,420),(975,420),(1000,455),(982,560),(966,700),(950,870),(935,1000),(920,1150),(897,1227),(830,1232),(797,1215),(805,1120),(820,950),(835,800),(850,620)]),
         F([(988,455),(1075,455),(1086,520),(1119,690),(1106,746),(1018,749),(978,600)]),
         F([(975,415),(1000,395),(1140,368),(1290,333),(1332,370),(1452,498),(1832,915),(1830,947),(1790,956),(1678,950),(1638,918),(1298,580),(1218,508),(1148,466),(1075,455),(1000,456)])],
  borda=F([(-200,180),(0,235),(150,277),(300,313),(450,357),(600,388),(720,428),(765,449),(800,448),(860,425),(930,414),(950,418),(1000,404),(1100,379),(1300,325),(1450,289),(1625,243),(1850,178),(2000,150)]),
  pes=F([(150,978),(860,1225),(1062,746),(1755,950)])),
 dict(D=42,
  pecas=[T([(600,435),(720,455),(860,483),(928,500),(928,552),(830,556),(760,572),(690,612),(600,702),(345,968),(300,975),(290,790),(330,750),(480,578)]),
         T([(918,505),(1052,478),(1062,550),(1086,750),(1107,950),(1128,1195),(1148,1318),(1140,1342),(1030,1345),(1015,1320),(993,1195),(973,1050),(948,780),(928,600)]),
         T([(862,555),(946,555),(950,800),(930,922),(846,930),(820,902),(840,750)]),
         T([(1048,482),(1100,466),(1320,416),(1372,460),(1442,545),(1902,1055),(1897,1076),(1810,1083),(1738,1072),(1698,1040),(1298,620),(1218,564),(1148,549),(1058,550)])],
  borda=T([(180,340),(240,362),(300,377),(500,408),(610,436),(700,447),(850,481),(945,503),(1000,489),(1100,464),(1180,449),(1320,419),(1450,387),(1600,349),(1700,319),(1780,299),(1960,255),(2100,225)]),
  pes=T([(1085,1340),(886,925),(1815,1076)])),
]
mesa1=poli([(843,1410),(990,1410),(990,1580),(824,1580),(833,1493)])
mesa2=poli([(930,1180),(1015,1180),(1016,1215),(1022,1257),(1027,1320),(1035,1375),(1039,1398),(1045,1440),(1049,1475),(1053,1510),(930,1510)])
mesa=np.maximum(mesa1,mesa2).astype(np.float32)/255; mesa=cv2.GaussianBlur(mesa,(0,0),0.7)
def refinar(m):
    ys,xs=np.where(m>0); c=(slice(max(ys.min()-30,0),min(ys.max()+30,H)),slice(max(xs.min()-30,0),min(xs.max()+30,W)))
    p=m[c]; g=np.full(p.shape,cv2.GC_BGD,np.uint8)
    g[cv2.dilate(p,np.ones((13,13),np.uint8))>0]=cv2.GC_PR_BGD; g[p>0]=cv2.GC_PR_FGD; g[cv2.erode(p,np.ones((11,11),np.uint8))>0]=cv2.GC_FGD
    cv2.grabCut(a[c],g,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK)
    r=np.zeros((H,W),np.uint8); r[c]=np.where((g==cv2.GC_FGD)|(g==cv2.GC_PR_FGD),255,0).astype(np.uint8)
    r=cv2.morphologyEx(r,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    return r
S4=4
def suave(x):
    g=cv2.resize(cv2.GaussianBlur(x.astype(np.float32)/255,(0,0),1.2),None,fx=S4,fy=S4,interpolation=cv2.INTER_CUBIC)
    return cv2.GaussianBlur(cv2.resize(((g>0.5)*255).astype(np.uint8),(W,H),interpolation=cv2.INTER_AREA),(0,0),0.6).astype(np.float32)/255
res=a.astype(np.float32).copy()
for n,c in enumerate(cadeiras):
    D=c['D']; b=c['borda']
    estof=poli([(b[0][0],b[0][1]-260)]+b+[(b[-1][0],b[-1][1]-260)]); ae=suave(estof)
    bruto=np.zeros((H,W),np.uint8)
    for p in c['pecas']: bruto|=poli(p)
    leg=refinar(bruto)&np.where(ae<0.5,255,0).astype(np.uint8)&np.where(mesa<0.5,255,0).astype(np.uint8)
    al=suave(leg)*(1-mesa)
    fonte=a.astype(np.float32); alf=al
    if n==1:   # pe esquerdo continua atras da mesinha: prolonga na propria direcao
        M=np.float32([[1,0,-17],[0,1,20]]); esq=al*(poli(c['pecas'][0]).astype(np.float32)/255)
        ext=cv2.warpAffine(esq,M,(W,H)); ef=cv2.warpAffine(fonte,M,(W,H),borderMode=cv2.BORDER_REPLICATE)
        ext=ext*(np.arange(W)[None,:]<1064)
        w=np.clip(ext-al,0,1)[...,None]; fonte=fonte*(1-w)+ef*w; alf=np.maximum(al,ext)
    # tira a base antiga (com a sombra de contato) do piso/tapete
    sai=cv2.dilate(np.where(al>0.03,255,0).astype(np.uint8),np.ones((9,9),np.uint8))
    for x,y in c['pes']: cv2.ellipse(sai,(int(x),int(y+4)),(34,11),0,0,360,255,-1)
    if n==0:                                         # sombras antigas dos pes
        sai|=poli([(238,1672),(425,1676),(425,1708),(238,1706)])
        sai|=poli([(500,1728),(600,1712),(690,1696),(772,1660),(838,1664),(850,1695),(765,1745),(665,1785),(560,1800),(498,1788)])
        cv2.ellipse(sai,(570,1775),(110,32),8,0,360,255,-1); cv2.ellipse(sai,(575,1618),(42,16),0,0,360,255,-1); cv2.ellipse(sai,(815,1682),(48,18),0,0,360,255,-1)
    else:
        cv2.ellipse(sai,(1262,1536),(62,22),8,0,360,255,-1); cv2.ellipse(sai,(1196,1438),(38,15),0,0,360,255,-1); cv2.ellipse(sai,(1428,1474),(48,18),0,0,360,255,-1)
    sai=(sai>0)&(ae<0.5)&(mesa<0.5)
    Mu=np.float32([[1,0,0],[0,1,-D]])
    novo=cv2.warpAffine(alf,Mu,(W,H))
    vis=sai&~((novo>0.995))
    proib=sai|(ae>0.02)|(mesa>0.02)|(cv2.dilate((al>0.03).astype(np.uint8),np.ones((11,11),np.uint8))>0)
    base=np.clip(res+0.5,0,255).astype(np.uint8)
    linha=[(0,1800),(220,1740),(403,1688),(487,1665),(620,1627),(823,1568),(1052,1500),(1135,1464),(1235,1440),(1385,1395),(1435,1378),(1700,1300)]
    tapete=np.arange(H)[:,None]>np.interp(np.arange(W),*zip(*linha))[None,:]
    box=[(150,1380,950,1800),(960,1200,1500,1580)][n]
    limpo_piso=np.zeros((H,W),bool); limpo_piso[box[1]:box[3],box[0]:box[2]]=True; limpo_piso&=~proib&~(cv2.dilate(tapete.astype(np.uint8),np.ones((15,15),np.uint8))>0)
    sl=direcao(a,cv2.erode(limpo_piso.astype(np.uint8),np.ones((7,7),np.uint8))>0)
    vp=vis&~tapete; vt=vis&tapete
    if vp.any(): base=np.where(vp[...,None],piso(base,vp,proib|vp|tapete,sl),base)
    if vt.any():
        ys,xs=np.where(vt); cr=(slice(max(ys.min()-110,0),min(ys.max()+130,H)),slice(max(xs.min()-130,0),min(xs.max()+130,W)))
        pr,it=preencher(base[cr],vt[cr],((proib|~tapete)&~vt)[cr],P=15,janela=110); sub=base[cr]; sub[vt[cr]]=pr[vt[cr]]
    res[vis]=base[vis]
    print('cadeira',n,'piso',int(vp.sum()),'tapete',int(vt.sum()),'direcao',round(sl,2),flush=True)
    if n==0:   # sombra projetada do pe da frente acompanha o pe
        sp=poli([(x,y-D) for x,y in [(520,1741),(603,1730),(681,1718),(780,1668),(806,1676),(722,1738),(646,1757),(522,1768)]]).astype(np.float32)/255
        res*=(1-0.24*cv2.GaussianBlur(sp,(0,0),5)*(1-cv2.warpAffine(alf,np.float32([[1,0,0],[0,1,-D]]),(W,H)))*(1-ae))[...,None]
    # sombra de contato nos pes novos e pes na nova posicao
    som=np.zeros((H,W),np.float32)
    for x,y in c['pes']: cv2.ellipse(som,(int(x+6),int(y-D+1)),(22,5),0,0,360,1.0,-1)
    som=cv2.GaussianBlur(som,(0,0),4)
    res*=(1-0.42*som*(1-novo)*(1-ae)*(1-mesa))[...,None]
    mv=cv2.warpAffine(fonte,Mu,(W,H),borderMode=cv2.BORDER_REPLICATE)
    # sombra do assento sobre a madeira
    sas=cv2.GaussianBlur(cv2.warpAffine(ae,np.float32([[1,0,0],[0,1,22]]),(W,H)),(0,0),11)
    mv=mv*(1-0.45*sas)[...,None]
    w=(novo*(1-ae)*(1-mesa))[...,None]; res=res*(1-w)+mv*w
    # estofado e mesinha originais por cima
    k=(ae*np.where(cv2.dilate(sai.astype(np.uint8),np.ones((15,15),np.uint8))>0,1,0))[...,None]; res=res*(1-k)+a*k
r=np.clip(res+0.5,0,255).astype(np.uint8)
if orig.shape[0]!=2048:   # volta ao tamanho original; fora da area alterada ficam os pixels originais
    n_=orig.shape[0]; mud=cv2.dilate((np.abs(r.astype(int)-a).max(2)>2).astype(np.uint8),np.ones((5,5),np.uint8)).astype(np.float32)
    mud=cv2.resize(mud,(n_,n_),interpolation=cv2.INTER_AREA)[...,None]
    fin=np.clip(orig*(1-mud)+cv2.resize(r,(n_,n_),interpolation=cv2.INTER_AREA)*mud+0.5,0,255).astype(np.uint8)
else: fin=r
cv2.imwrite(S+'125330_amb_pes%s.png'%('' if COR=='Bege' else '_'+COR),fin)
if COR!='Bege': sys.exit(0)
print('area alterada %.1f%%'%(100*(np.abs(r.astype(int)-a).max(2)>6).mean()))
def q(i,t,h):
    i=cv2.resize(i,(int(i.shape[1]*h/i.shape[0]),h),interpolation=cv2.INTER_AREA); f=np.full((h+44,i.shape[1],3),255,np.uint8); f[44:]=i
    cv2.putText(f,t,(12,30),0,0.8,(0,0,0),2,cv2.LINE_AA); return f
cv2.imwrite(S+'125330_amb_pes_comparar.jpg',np.hstack([q(a,'Atual',800),np.full((844,8,3),60,np.uint8),q(r,'So os pes subiram',800)]),[1,94])
cv2.imwrite(S+'ver_desc.jpg',r[1150:1800,150:1500])
