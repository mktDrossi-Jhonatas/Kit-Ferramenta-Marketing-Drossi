import sys,numpy as np,cv2
from PIL import Image
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/k92020/'
i=np.array(Image.open(open('saida_Whisky2.txt',encoding='utf-8').read().strip()).convert('RGB')); H,W=i.shape[:2]
m=cv2.resize(np.array(Image.open(sys.argv[1]).convert('L')),(W,H))
v=i.astype(np.float32); v[m<128]=v[m<128]*0.35+np.array([200,60,200])*0.65; v=v.astype(np.uint8)
c,_=cv2.findContours((m>127).astype(np.uint8),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE); cv2.drawContours(v,c,-1,(0,255,0),1)
print(W,H,int((m>127).sum())); Image.fromarray(v[950:1650,520:1420]).resize((1800,1400),Image.LANCZOS).save(S+'masc_amb.jpg',quality=94)
