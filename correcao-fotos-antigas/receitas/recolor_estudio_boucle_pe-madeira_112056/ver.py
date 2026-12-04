import cv2,numpy as np,glob,sys,json
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/k112056/'
def ler(p,f=1): return cv2.imdecode(np.fromfile(p,np.uint8),f)
d=glob.glob('W:/2026/Corre*/_site/Marisa/112056 *')[0].replace(chr(92),'/')+'/'
i=ler(d+json.load(open('fontes.json'))['frente45']); H,W=i.shape[:2]
m=cv2.resize(ler(sys.argv[1],0),(W,H)); print(i.shape,m.shape,int((m>127).sum()))
v=i.astype(np.float32); v[m<128]=v[m<128]*0.35+np.array([200,60,200])*0.65
c,_=cv2.findContours((m>127).astype(np.uint8),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE); v=v.astype(np.uint8); cv2.drawContours(v,c,-1,(0,255,0),1)
cv2.imwrite(S+sys.argv[2],v[400:1720,80:1970],[1,92])
