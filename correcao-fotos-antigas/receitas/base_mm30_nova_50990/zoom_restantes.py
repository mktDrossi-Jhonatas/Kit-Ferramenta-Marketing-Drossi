import cv2,numpy as np,glob
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/base_mm30/'
def ler(ref,rel):
    d=glob.glob('W:/2026/Corre*/_site/*/%s *'%ref)[0].replace(chr(92),'/')+'/'; i=cv2.imdecode(np.fromfile(d+rel,np.uint8),1); print(ref,rel,i.shape[0]); return cv2.resize(i,(2048,2048),interpolation=cv2.INTER_CUBIC)
def q(i,t,w=760,h=560):
    e=min(w/i.shape[1],h/i.shape[0]); i=cv2.resize(i,None,fx=e,fy=e,interpolation=cv2.INTER_CUBIC); f=np.full((h+36,w,3),210,np.uint8); f[36:36+i.shape[0],:i.shape[1]]=i
    cv2.putText(f,t,(8,26),0,0.8,(0,0,0),2); return f
a=ler(31037,'_novas/Bege_ambiente_runr4tYY4_1_v1.png')
b=ler(32523,'_enviadas/magnific_tire-esse-vaso-da-frente-da-poltrona_CqGsy7dEEy.png')
c=ler(32523,'_novas/Azul-Marinho_ambiente_recolor_rcmwf1_v1.jpg')
l=[q(a[1200:1620,750:1550],'31037 ambiente'),q(b[1080:1560,60:620],'32523 esquerda (Bege)'),q(b[1300:1900,1300:1980],'32523 direita (Bege)'),
   q(c[1080:1560,60:620],'32523 esquerda (Azul)'),q(c[1300:1900,1300:1980],'32523 direita (Azul)'),q(a,'31037 inteira')]
cv2.imwrite(S+'restantes_zoom.jpg',np.vstack([np.hstack(l[:3]),np.hstack(l[3:])]),[1,93])
