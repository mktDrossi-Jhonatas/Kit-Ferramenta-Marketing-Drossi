import cv2,numpy as np,glob
from descer_amb import descer
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/base_mm30/'
d=glob.glob('W:/2026/Corre*/_site/*/125066 *')[0].replace(chr(92),'/')+'/'
m=cv2.imread('m_125066_amb.png',0)
borda=[(466,766.3),(483,762.3),(501,760),(514,758),(531,755.8),(561,751.3),(580,749.3),(611,744.8),(649,739),(697,732.3)]
cv2.fillPoly(m,[np.round(np.array(borda+[(697,800),(466,800)])*16).astype(np.int32)],0,cv2.LINE_AA,4)
cv2.imwrite('m_125066_amb_seg.png',m)
src=open('../recolor_estudio_giratoria-mm30_50990/contorno.py',encoding='utf-8').read()
src=src.replace("d=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/50990 *')[0]+'/'\n","").replace("F=json.load(open('fontes.json'))\n","F={'125066_amb':'_novas/Bege_ambiente_run7z33sa_1_v1.png'}\n").replace("for t in json.load(open('fontes.json')):","for t in F:")
exec(src,{'d':d})
a=cv2.imdecode(np.fromfile(d+'_novas/Bege_ambiente_run7z33sa_1_v1.png',np.uint8),1)
m=cv2.imread('m_125066_amb_suave.png',0).astype(np.float32)/255
l=[('Atual',a)]
for D in (28,):
    r=descer(a,m,D,640); cv2.imwrite(S+'125066_amb_descida_%d.png'%D,r); l.append(('Poltrona descida %d px'%D,r))
def q(i,t,h):
    i=cv2.resize(i,(int(i.shape[1]*h/i.shape[0]),h),interpolation=cv2.INTER_CUBIC if h>i.shape[0] else cv2.INTER_AREA); f=np.full((h+44,i.shape[1],3),255,np.uint8); f[44:]=i
    cv2.putText(f,t,(12,30),0,0.8,(0,0,0),2,cv2.LINE_AA); return f
def fila(v):
    o=[]
    for c in v: o+=[c,np.full((c.shape[0],8,3),60,np.uint8)]
    return np.hstack(o[:-1])
cv2.imwrite(S+'125066_amb_descida_comparar.jpg',fila([q(i,t,760) for t,i in l]),[1,94])
cv2.imwrite(S+'125066_amb_descida_zoom.jpg',fila([q(i[440:940,300:790],t,600) for t,i in l]),[1,94])
