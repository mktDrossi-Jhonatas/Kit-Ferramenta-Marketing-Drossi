# mascara da frente = a aprovada da 112056 (mesmo estofado no mesmo lugar), tirando o ferro novo
import glob,numpy as np,cv2
from PIL import Image
d=glob.glob('W:/2026/Corre*/_site/Marisa/111439 *')[0].replace(chr(92),'/')+'/'
i=np.array(Image.open(d+'_novas/Bege_frente45_base112056_v2.png').convert('RGB'),np.float32)/255
a=np.array(Image.open('../recolor_estudio_boucle_pe-madeira_112056/m_frente45_suave.png').convert('L').resize((i.shape[1],i.shape[0])),np.float32)/255
L=cv2.cvtColor(i,cv2.COLOR_RGB2LAB)[...,0]
claro=np.clip((cv2.GaussianBlur(L,(0,0),0.6)-35)/40,0,1)
perto=cv2.dilate((L<40).astype(np.uint8),np.ones((5,5),np.uint8))>0
a=np.where(perto,np.minimum(a,claro),a)
Image.fromarray(np.round(a*255).astype(np.uint8)).save('m_frente45_suave.png'); print(int((a>0.5).sum()))
