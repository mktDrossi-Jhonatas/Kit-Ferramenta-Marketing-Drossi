# 125066 ambientes: poltrona descida 28 px (Bege aprovado) nas 3 cores; mascara propria por cor; salva arquivos NOVOS
import cv2,numpy as np,glob,os
from descer_amb import descer
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/base_mm30/'
d=glob.glob('W:/2026/Corre*/_site/*/125066 *')[0].replace(chr(92),'/')+'/'
F={'Verde':'_novas/Verde_ambiente_flow2img_xNJOPe_v1.png','Whisky':'_novas/Whisky_ambiente_flow2img_xNJOZi_v1.png'}
borda=[(466,766.3),(483,762.3),(501,760),(514,758),(531,755.8),(561,751.3),(580,749.3),(611,744.8),(649,739),(697,732.3)]
base=open('../recolor_estudio_giratoria-mm30_50990/contorno.py',encoding='utf-8').read().replace("d=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/50990 *')[0]+'/'\n","").replace("F=json.load(open('fontes.json'))\n","F=F2\n").replace("for t in json.load(open('fontes.json')):","for t in F2:")
a={'Bege':cv2.imdecode(np.fromfile(d+'_novas/Bege_ambiente_run7z33sa_1_v1.png',np.uint8),1)}; r={}
for c,rel in F.items():
    a[c]=cv2.imdecode(np.fromfile(d+rel,np.uint8),1); print(c,a[c].shape)
    m=cv2.imread('m_125066_amb_%s.png'%c,0); assert m.shape==(1024,1024)==a[c].shape[:2]
    cv2.fillPoly(m,[np.round(np.array(borda+[(697,800),(466,800)])*16).astype(np.int32)],0,cv2.LINE_AA,4)
    t='125066_amb_'+c; cv2.imwrite('m_%s_seg.png'%t,m); exec(base,{'F2':{t:rel},'d':d})
for c in ('Bege','Verde','Whisky'):
    m=cv2.imread('m_125066_amb%s_suave.png'%('' if c=='Bege' else '_'+c),0).astype(np.float32)/255
    r[c]=descer(a[c],m,28,640)
x=cv2.imread(S+'125066_amb_descida_28.png'); print('Bege x aprovado',int(np.abs(x.astype(int)-r['Bege']).max()))
for c in r:
    alvo=d+'_novas/'+c+'_ambiente_descido_v1.png'; assert not os.path.exists(alvo),alvo
    open(alvo,'xb').write(cv2.imencode('.png',r[c])[1].tobytes()); print('salvo',c)
def q(i,t,h):
    i=cv2.resize(i,(int(i.shape[1]*h/i.shape[0]),h),interpolation=cv2.INTER_CUBIC if h>i.shape[0] else cv2.INTER_AREA); f=np.full((h+44,i.shape[1],3),255,np.uint8); f[44:]=i
    cv2.putText(f,t,(12,30),0,0.8,(0,0,0),2,cv2.LINE_AA); return f
def fila(v):
    o=[]
    for c in v: o+=[c,np.full((c.shape[0],8,3),60,np.uint8)]
    return np.hstack(o[:-1])
g=fila([q(r[c],c,700) for c in r]); z=fila([q(r[c][420:830,290:790],c,500) for c in r]); z=cv2.resize(z,(g.shape[1],int(z.shape[0]*g.shape[1]/z.shape[1])))
cv2.imwrite(S+'125066_amb_cores.jpg',np.vstack([g,np.full((8,g.shape[1],3),60,np.uint8),z]),[1,94])
cv2.imwrite(S+'125066_amb_antes.jpg',fila([q(a[c],c+' atual',600) for c in r]),[1,92])
