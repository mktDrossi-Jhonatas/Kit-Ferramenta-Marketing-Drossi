# costas: tira sobras no ferro limitando pela mascara limpa do Bege (mesmo enquadramento)
import numpy as np,cv2
from PIL import Image
w=np.array(Image.open('m_costas45_seg.png'))>127; b=np.array(Image.open('../m_costas45_seg.png'))>127
o=(w&(cv2.dilate(b.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))>0)).astype(np.uint8)
o=cv2.morphologyEx(o,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))
Image.fromarray(o*255).save('m_costas45_seg.png'); print(int(w.sum()),'->',int(o.sum()))
