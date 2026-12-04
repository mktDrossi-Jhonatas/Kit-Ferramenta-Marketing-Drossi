# 33943 ambiente (2 poltronas + puff): desce TODO o estofado junto D px (a sobreposicao entre as pecas se mantem). uso: python teste_33943.py D
import cv2,numpy as np,glob,sys
import preencher as P
_o=P.preencher
def por_partes(img,alvo,proibido,*ar,**k):
    h,w=alvo.shape; out=img.copy(); total=0
    n,lb,st,_=cv2.connectedComponentsWithStats(cv2.dilate(alvo.astype(np.uint8),np.ones((15,15),np.uint8)))
    for j in range(1,n):
        parte=alvo&(lb==j)
        if not parte.any(): continue
        x,y,ww,hh=st[j,:4]; c=(slice(max(y-170,0),min(y+hh+170,h)),slice(max(x-170,0),min(x+ww+170,w)))
        r,i=_o(out[c],parte[c],(proibido|(alvo&(lb>j)))[c],P=17,janela=140); sub=out[c]; sub[parte[c]]=r[parte[c]]; total+=i
    return out,total
P.preencher=por_partes
from descer_amb import descer
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/base_mm30/'
d=glob.glob('W:/2026/Corre*/_site/*/33943 *')[0].replace(chr(92),'/')+'/_novas/'
a=cv2.imdecode(np.fromfile(d+'Bege_ambiente_runfj09yp_1_v1.png',np.uint8),1); H,W=a.shape[:2]; D=int(sys.argv[1])
m=cv2.imread('../../data/mascaras/elisa-10___novas_Bege_ambiente_runfj09yp_1_v1.png.png',0)
G=4; g=cv2.resize(cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),0.8),None,fx=G*2,fy=G*2,interpolation=cv2.INTER_CUBIC)
al=cv2.GaussianBlur(cv2.resize(((g>0.5)*255).astype(np.uint8),(W,H),interpolation=cv2.INTER_AREA),(0,0),0.6).astype(np.float32)/255
from contorno_px import encostar
al=encostar(a,al); cv2.imwrite('m_33943_amb_suave.png',np.round(al*255).astype(np.uint8))
# regiao dos pes (so ali a sombra nova pode escurecer a madeira; o piso fica fora)
pes=np.zeros((H,W),np.uint8)
def poli(p): cv2.fillPoly(pes,[np.round(np.array(p,float)*1.024).astype(np.int32)],1)
poli([(255,1495),(390,1340),(640,1325),(760,1505),(715,1515),(590,1370),(520,1365),(500,1585),(455,1585),(470,1370),(420,1370),(290,1515)])
poli([(765,1640),(890,1420),(1130,1415),(1270,1665),(1225,1668),(1095,1465),(1030,1460),(995,1740),(960,1740),(975,1455),(925,1465),(800,1650)])
poli([(1265,1305),(1460,1300),(1570,1450),(1530,1458),(1420,1345),(1390,1345),(1435,1530),(1400,1530),(1345,1335),(1265,1335)])
res=descer(a,al,D,1250,retalhos=True,pes=pes)
def estrutura(res):
    # cortina/esquadria (linhas verticais): continua cada coluna; peitoril: continua a borda ao longo da inclinacao
    md=cv2.warpAffine(al,np.float32([[1,0,0],[0,1,D]]),(W,H))
    t8=(al>0.02); tir=cv2.dilate(t8.astype(np.uint8),np.ones((5,5),np.uint8))>0
    for k in range(1,8): tir[:-k]|=t8[k:]
    mov=cv2.warpAffine(a.astype(np.float32),np.float32([[1,0,0],[0,1,D]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    novo=res.astype(np.float32).copy()
    def aplica(x,ys,val):
        for y,v in zip(ys,val): novo[y,x]=v*(1-md[y,x])+mov[y,x]*md[y,x]
    for x0,x1,y0,y1 in ((200,800,780,1090),):
        for x in range(x0,x1):
            ys=np.where(tir[y0:y1,x]&(md[y0:y1,x]<0.995))[0]+y0
            if not len(ys): continue
            t=np.where(tir[y0:y1,x])[0][0]+y0
            aplica(x,ys,a[np.clip(2*t-1-ys,0,H-1),x].astype(np.float32))
    # peitoril: abaixo da reta, amostra uma coluna livre a direita na mesma altura relativa; acima, continua a esquadria
    L=lambda x:1017-0.07*(x-870)
    topo={}
    for x in range(735,893):
        ys=np.where(tir[930:1095,x])[0]
        t=(ys[0]+930) if len(ys) else 1095
        topo[x]=np.median(a[t-7:t-1,x].astype(np.float32),0)
    xs_=np.array(sorted(topo)); T=cv2.GaussianBlur(np.stack([topo[x] for x in xs_])[None].astype(np.float32),(0,0),3,sigmaY=0.1)[0]
    ruido=cv2.GaussianBlur(np.random.default_rng(3).normal(0,1.4,(H,W)).astype(np.float32),(0,0),0.7)
    for i,x in enumerate(xs_):
        ys=np.where(tir[930:1095,x]&(md[930:1095,x]<0.995))[0]+930
        if not len(ys): continue
        xr=int(920+abs((x-893)%24-12)); val=[]
        for y in ys:
            v=y-L(x); yy=float(np.clip(L(xr)+v,0,H-2)); y0_=int(yy); f_=yy-y0_
            ref=np.median(a[y0_,916:938].astype(np.float32)+0,0)*0+(a[y0_,xr].astype(np.float32)*(1-f_)+a[y0_+1,xr].astype(np.float32)*f_)
            acima=T[i]+ruido[y,x]
            k=np.clip((v+25)/3,0,1)
            val.append(acima*(1-k)+ref*k)
        aplica(x,ys,val)
    z=np.clip(novo,0,255).astype(np.uint8)
    q=(np.abs(z.astype(int)-res).max(2)>0); bl=cv2.GaussianBlur(z,(3,1),0); z[q&(md<0.5)]=bl[q&(md<0.5)]
    return z
res=estrutura(res)
cv2.imwrite(S+'33943_amb_descido_%d.png'%D,res)
