# refina a mascara local com GrabCut em 2K (gratis): nucleo certo = couro, fundo certo = longe da peca e ferro preto
import numpy as np,cv2
from PIL import Image
from scipy.ndimage import binary_fill_holes
i=np.array(Image.open(open('saida_Whisky2.txt',encoding='utf-8').read().strip()).convert('RGB'))
m=(np.array(Image.open('m_amb_orig.png').convert('L').resize((2048,2048)))>127).astype(np.uint8)
E=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
lab=cv2.cvtColor(i.astype(np.float32)/255,cv2.COLOR_RGB2LAB); chroma=np.hypot(lab[...,1],lab[...,2])
couro=((chroma>20)&(lab[...,1]>7)).astype(np.uint8)
g=np.full(m.shape,cv2.GC_BGD,np.uint8)
g[cv2.dilate(m,E(41))>0]=cv2.GC_PR_BGD
g[(cv2.dilate(m,E(13))>0)&(couro>0)]=cv2.GC_PR_FGD
g[m>0]=cv2.GC_PR_FGD
g[(cv2.erode(m,E(25))>0)&(couro>0)]=cv2.GC_FGD
g[(lab[...,0]<16)&(chroma<7)]=cv2.GC_BGD
x,y,w,h=cv2.boundingRect(cv2.dilate(m,E(61))); sub=g[y:y+h,x:x+w].copy()
bg=np.zeros((1,65)); fg=np.zeros((1,65)); cv2.grabCut(cv2.cvtColor(i[y:y+h,x:x+w],cv2.COLOR_RGB2BGR),sub,None,bg,fg,8,cv2.GC_INIT_WITH_MASK)
o=np.zeros_like(m); o[y:y+h,x:x+w]=((sub==cv2.GC_FGD)|(sub==cv2.GC_PR_FGD)).astype(np.uint8)
o=cv2.morphologyEx(o,cv2.MORPH_OPEN,E(7)); n,L,st,_=cv2.connectedComponentsWithStats(o)
o=(L==1+np.argmax(st[1:,4])).astype(np.uint8); o=cv2.morphologyEx(o,cv2.MORPH_CLOSE,E(5))
from scipy.ndimage import binary_fill_holes; o=binary_fill_holes(o).astype(np.uint8); cv2.fillPoly(o,[np.array([[1047,1095],[1141,1095],[1141,1132],[1090,1130],[1062,1128],[1050,1130]],np.int32)],0); Image.fromarray(o*255).save('m_amb_seg.png'); print(int(m.sum()),'->',int(o.sum()))
