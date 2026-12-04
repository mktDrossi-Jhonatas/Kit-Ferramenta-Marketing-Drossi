import cv2,numpy as np,glob,sys
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/base_mm30/'
d=glob.glob('W:/2026/Corre*/_site/*/33943 *')[0].replace(chr(92),'/')+'/_novas/'
a=cv2.imdecode(np.fromfile(d+'Bege_ambiente_runfj09yp_1_v1.png',np.uint8),1)
l=[('Atual',a)]+[('%s px'%D,cv2.imread(S+'33943_amb_descido_%s.png'%D)) for D in sys.argv[1:]]
def q(i,t,h):
    i=cv2.resize(i,(int(i.shape[1]*h/i.shape[0]),h),interpolation=cv2.INTER_AREA); f=np.full((h+44,i.shape[1],3),255,np.uint8); f[44:]=i
    cv2.putText(f,t,(12,30),0,0.8,(0,0,0),2,cv2.LINE_AA); return f
def fila(v):
    o=[]
    for c in v: o+=[c,np.full((c.shape[0],8,3),60,np.uint8)]
    return np.hstack(o[:-1])
cv2.imwrite(S+'33943_amb_alturas.jpg',fila([q(i,t,760) for t,i in l]),[1,94])
cv2.imwrite(S+'33943_amb_base.jpg',fila([q(i[1150:1800,230:1620],t,420) for t,i in l]),[1,94])
cv2.imwrite(S+'ver_desc.jpg',l[-1][1][800:1800,100:1800])
