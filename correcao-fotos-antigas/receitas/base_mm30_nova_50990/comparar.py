# folha: antes | nova | base do anuncio | detalhes | banco
import cv2, numpy as np, glob, json
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/base_mm30/'
def ler(p): return cv2.imdecode(np.fromfile(p,np.uint8),1)
d=[x for x in glob.glob('W:/2026/Corre*/_site/*/50990 *')][0].replace(chr(92),'/')
a=ler(d+'/_novas/Bege_frente45_2k_7zATcs_banco_v1.jpg')
n=ler(open('saida_frente45_basenova.txt',encoding='utf-8').read().strip())
r=ler('C:/Users/USER/Desktop/Projeto/Kit-Ferramenta-Marketing-Drossi/correcao-fotos-antigas/referencias_bases/mm30_avulsa/base_mm30_avulsa_1.jpg')
print(a.shape,n.shape)
def lab(img,box):
    h,w=img.shape[:2]; x0,y0,x1,y1=box
    c=img[int(y0*h):int(y1*h),int(x0*w):int(x1*w)].astype(np.float32)/255
    return np.median(cv2.cvtColor(c,cv2.COLOR_BGR2LAB).reshape(-1,3),0)
for nm,box in [('encosto',(.45,.22,.55,.30)),('frente',(.35,.62,.45,.66))]:
    print(nm,'antes',lab(a,box).round(1),'nova',lab(n,box).round(1))
def q(img,h,t):
    img=cv2.resize(img,(int(img.shape[1]*h/img.shape[0]),h),interpolation=cv2.INTER_AREA)
    f=np.full((h+50,img.shape[1],3),255,np.uint8); f[50:]=img
    cv2.putText(f,t,(12,35),0,0.9,(0,0,0),2,cv2.LINE_AA); return f
sep=lambda h:np.full((h,12,3),60,np.uint8)
cols=[q(a,900,'Antes'),q(n,900,'Nova (IA)'),q(r,900,'Base do anuncio')]
o=[]
for c in cols: o+= [c,sep(950)]
cv2.imwrite(S+'50990_basenova_ia_comparar.jpg',np.hstack(o[:-1]),[1,92])
h=n.shape[0]
z=n[int(h*.6):]
cv2.imwrite(S+'50990_basenova_ia_zoom.jpg',cv2.resize(z,(1400,int(z.shape[0]*1400/z.shape[1]))),[1,92])
cv2.imwrite(S+'50990_frente_basenova_ia.jpg',n,[1,95])
