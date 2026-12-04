import cv2,numpy as np,glob,sys,json
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/k92034/'
def ler(p,f=1): return cv2.imdecode(np.fromfile(p,np.uint8),f)
d=glob.glob('W:/2026/Corre*/_site/Marisa/92034 *')[0].replace(chr(92),'/')+'/'
F=json.load(open('fontes.json')); sufixo=sys.argv[1]; fila=[]
for t,f in F.items():
    i=ler(d+f); H,W=i.shape[:2]; m=cv2.resize(ler(f'm_{t}_{sufixo}.png',0),(W,H))
    v=i.astype(np.float32); v[m<128]=v[m<128]*0.35+np.array([200,60,200])*0.65; v=v.astype(np.uint8)
    c,_=cv2.findContours((m>127).astype(np.uint8),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE); cv2.drawContours(v,c,-1,(0,255,0),1)
    print(t,int((m>127).sum())); fila.append(cv2.resize(v[120:900,:],None,fx=1.4,fy=1.4,interpolation=cv2.INTER_NEAREST))
cv2.imwrite(S+'masc_'+sufixo+'.jpg',np.vstack(fila),[1,92])
