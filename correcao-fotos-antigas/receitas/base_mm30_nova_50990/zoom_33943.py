import cv2,numpy as np,glob
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/base_mm30/'
d=glob.glob('W:/2026/Corre*/_site/*/33943 *')[0].replace(chr(92),'/')+'/_novas/'
a=cv2.imdecode(np.fromfile(d+'Bege_ambiente_runfj09yp_1_v1.png',np.uint8),1)
x0,x1,y0,y1=0,2048,1000,2048
c=a[y0:y1].copy()
for x in range(100,2048,100): cv2.line(c,(x,0),(x,12),(255,0,255),2); cv2.putText(c,str(x),(x-20,28),0,0.55,(255,0,255),1)
for y in range(1100,2048,100): cv2.line(c,(0,y-y0),(12,y-y0),(255,0,255),2); cv2.putText(c,str(y),(16,y-y0+5),0,0.55,(255,0,255),1)
cv2.imwrite(S+'k33_zoom.jpg',c,[1,92])
