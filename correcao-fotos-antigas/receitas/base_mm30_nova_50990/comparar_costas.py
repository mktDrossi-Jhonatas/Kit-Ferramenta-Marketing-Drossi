# leva so o centro da base (resultado da IA) para a costas atual, sem tocar no estofado; folha de comparacao
import cv2, numpy as np, glob
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/base_mm30/'
def ler(p,f=1): return cv2.imdecode(np.fromfile(p,np.uint8),f)
d=glob.glob('W:/2026/Corre*/_site/*/50990 *')[0].replace(chr(92),'/')
a=ler(d+'/_novas/Bege_costas45_2k_5O76QO_banco_v1.jpg'); real=ler(d+'/Bege/foto_03.jpg')
n=ler(open('saida_costas45_mecanismo.txt',encoding='utf-8').read().strip())
print(a.shape,n.shape)
if n.shape!=a.shape: n=cv2.resize(n,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_LANCZOS4)
# alinhamento fino pela vizinhanca da base
g=lambda i:cv2.cvtColor(i[1150:1750,700:1550],cv2.COLOR_BGR2GRAY).astype(np.float32)
(dx,dy),resp=cv2.phaseCorrelate(g(a),g(n)); print('deslocamento',round(dx,2),round(dy,2),round(resp,2))
dif=np.abs(n.astype(float)-a).mean(2)
for nm,(x0,y0,x1,y1) in dict(encosto=(1150,500,1450,800),braco=(250,800,450,1050),saia=(1150,1180,1350,1250),pe=(800,1550,900,1700),fundo=(100,100,400,400)).items():
    L=lambda i:np.median(cv2.cvtColor(i[y0:y1,x0:x1].astype(np.float32)/255,cv2.COLOR_BGR2LAB).reshape(-1,3),0).round(1)
    print(nm,'atual',L(a),'nova',L(n),'dif media',dif[y0:y1,x0:x1].mean().round(1))
def q(i,t,h=850):
    i=cv2.resize(i,(int(i.shape[1]*h/i.shape[0]),h),interpolation=cv2.INTER_AREA); f=np.full((h+50,i.shape[1],3),255,np.uint8); f[50:]=i
    cv2.putText(f,t,(14,35),0,0.9,(0,0,0),2,cv2.LINE_AA); return f
def fila(l):
    o=[]
    for c in l: o+=[c,np.full((c.shape[0],10,3),60,np.uint8)]
    return np.hstack(o[:-1])
cv2.imwrite(S+'50990_costas_mec_comparar.jpg',fila([q(a,'Atual'),q(n,'Nova (IA)'),q(real,'Foto real do site')]),[1,93])
z=lambda i:i[1100:1500,850:1400]
r=real[int(real.shape[0]*.58):int(real.shape[0]*.76),int(real.shape[1]*.28):int(real.shape[1]*.72)]
cv2.imwrite(S+'50990_costas_mec_zoom.jpg',fila([q(z(a),'Atual',600),q(z(cv2.imdecode(np.fromfile(S+'50990_costas_teste.jpg',np.uint8),1)),'Colagem',600),q(z(n),'Nova (IA)',600),q(r,'Foto real',600)]),[1,93])
c=ler(S+'50990_costas_teste.jpg')
print('colagem: px alterados',int((np.abs(c.astype(int)-a).max(2)>12).sum()))
cv2.imwrite(S+'50990_costas_colagem_comparar.jpg',fila([q(a,'Atual'),q(c,'Colagem (sem creditos)'),q(real,'Foto real do site')]),[1,93])
cv2.imwrite(S+'50990_costas_colagem_zoom.jpg',fila([q(z(a),'Atual',700),q(z(c),'Colagem',700),q(r,'Foto real',700)]),[1,93])
