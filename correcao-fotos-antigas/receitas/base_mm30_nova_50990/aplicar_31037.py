# 31037: costas abaixadas 30 px (aprovado) nas 7 cores; arquivos NOVOS em _novas + folhas
import cv2,numpy as np,glob,os,json
from abaixar import abaixar
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/base_mm30/'
F=json.load(open('costas_fontes.json',encoding='utf-8'))
m=cv2.imread('m_31037_costas_suave.png',0).astype(np.float32)/255
ler=lambda p:cv2.imdecode(np.fromfile(p,np.uint8),1)
d=glob.glob('W:/2026/Corre*/_site/*/31037 *')[0].replace(chr(92),'/')+'/_novas/'
l=[];antes=[]
for c in ('Bege','Azul Marinho','Cinza','Grafite','Marrom','Marrom Rato','Preto'):
    a=ler(F['elisa-2|'+c]); r=abaixar(a,m,30,folga=9)
    alvo=d+c.replace(' ','-')+'_costas45_abaixada_v1.png'; assert not os.path.exists(alvo),alvo
    open(alvo,'xb').write(cv2.imencode('.png',r)[1].tobytes()); print('salvo',os.path.basename(alvo))
    l.append((c,r)); antes.append((c,a))
x=ler(S+'31037_costas_abaixada_30.png'); print('Bege igual ao aprovado',int(np.abs(x.astype(int)-l[0][1]).max()))
def q(i,t,h):
    i=cv2.resize(i,(int(i.shape[1]*h/i.shape[0]),h),interpolation=cv2.INTER_CUBIC if h>i.shape[0] else cv2.INTER_AREA); f=np.full((h+44,i.shape[1],3),255,np.uint8); f[44:]=i
    cv2.putText(f,t,(12,30),0,0.8,(0,0,0),2,cv2.LINE_AA); return f
def fila(v):
    o=[]
    for c in v: o+=[c,np.full((c.shape[0],8,3),60,np.uint8)]
    return np.hstack(o[:-1])
def grade(h,corte,nome):
    t=[q(i[corte],c,h) for c,i in l]
    while len(t)%4: t.append(np.full_like(t[0],255))
    a,b=fila(t[:4]),fila(t[4:]); cv2.imwrite(S+nome,np.vstack([a,np.full((8,a.shape[1],3),60,np.uint8),b]),[1,94])
grade(600,(slice(None),slice(None)),'31037_costas_cores.jpg')
grade(420,(slice(540,820),slice(300,800)),'31037_costas_cores_zoom.jpg')
grade(330,(slice(60,330),slice(40,984)),'31037_costas_cores_topo.jpg')
