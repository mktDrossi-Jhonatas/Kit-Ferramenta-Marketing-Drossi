import cv2,numpy as np,glob
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/base_mm30/'
d=glob.glob('W:/2026/Corre*/_site/*/125330 *')[0].replace(chr(92),'/')+'/_novas/'
a=cv2.imdecode(np.fromfile(d+'Bege_ambiente_runKyS7B9_1_v1.png',np.uint8),1)
def z(x0,x1,y0,y1,S_,nome):
    c=cv2.resize(a[y0:y1,x0:x1],None,fx=S_,fy=S_,interpolation=cv2.INTER_CUBIC)
    for x in range((x0//50+1)*50,x1,50): cv2.line(c,(int((x-x0)*S_),0),(int((x-x0)*S_),16),(255,0,255),2); cv2.putText(c,str(x),(int((x-x0)*S_)-18,34),0,0.55,(255,0,255),1)
    for y in range((y0//50+1)*50,y1,50): cv2.line(c,(0,int((y-y0)*S_)),(16,int((y-y0)*S_)),(255,0,255),2); cv2.putText(c,str(y),(20,int((y-y0)*S_)+6),0,0.55,(255,0,255),1)
    cv2.imwrite(S+nome,c)
z(220,860,1360,1800,3,'pes1.jpg'); z(960,1460,1200,1500,4,'pes2.jpg')
