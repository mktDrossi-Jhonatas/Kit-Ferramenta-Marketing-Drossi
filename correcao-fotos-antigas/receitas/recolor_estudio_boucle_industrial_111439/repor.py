# recoloca o estofado ORIGINAL aprovado (112056) sobre a foto com a base trocada; gratis
import glob,os,numpy as np,cv2
from PIL import Image
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/k111439/'
def d(p): return glob.glob('W:/2026/Corre*/_site/Marisa/'+p)[0].replace(chr(92),'/')
o=np.array(Image.open(d('112056 */_novas/Bege_frente45_2k_m1LpgZ_v1.png')).convert('RGB'),np.float32)
nf=open('saida_base.txt',encoding='utf-8').read().strip(); n=np.array(Image.open(nf).convert('RGB').resize((o.shape[1],o.shape[0]),Image.LANCZOS),np.float32)
m=np.array(Image.open('../recolor_estudio_boucle_pe-madeira_112056/m_frente45_suave.png').convert('L').resize((o.shape[1],o.shape[0])),np.float32)/255
core=cv2.erode((m>0.5).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))
L=cv2.cvtColor(n/255,cv2.COLOR_RGB2LAB)[...,0]
ferro=cv2.dilate((cv2.GaussianBlur(L,(0,0),0.7)<48).astype(np.uint8),np.ones((25,25),np.uint8))
core[ferro>0]=0
a=cv2.GaussianBlur(core.astype(np.float32),(0,0),4.0)*(core>0)
out=np.clip(n*(1-a[...,None])+o*a[...,None]+0.5,0,255).astype(np.uint8)
dest=d('111439 *')+'/_novas/Bege_frente45_base112056_v2.png'; assert not os.path.exists(dest); Image.fromarray(out).save(dest)
lab=cv2.cvtColor(out.astype(np.float32)/255,cv2.COLOR_RGB2LAB); print('cor',np.round(np.median(lab[core>0],0),1))
im=Image.fromarray(out); im.save(S+'111439_frente_final_prev.jpg',quality=95)
z=Image.new('RGB',(1800,600),'white')
for i,box in enumerate([(120,850,620,1350),(1250,1150,1750,1650),(550,1050,1050,1550)]): z.paste(im.crop(box).resize((600,600),Image.LANCZOS),(i*600,0))
z.save(S+'111439_bordas.jpg',quality=95)
# borda estofado x ferro: alisa o serrilhado da linha com contorno suave
dark=(cv2.cvtColor(out.astype(np.float32)/255,cv2.COLOR_RGB2LAB)[...,0]<48).astype(np.float32)
lisa=(cv2.GaussianBlur(dark,(0,0),2.2)>0.5).astype(np.float32)
faixa=((cv2.dilate(dark.astype(np.uint8),np.ones((13,13),np.uint8))>0)&(cv2.dilate((1-dark).astype(np.uint8),np.ones((13,13),np.uint8))>0)&(cv2.dilate(core,np.ones((41,41),np.uint8))>0)).astype(np.float32)
preto=np.array([np.median(out[...,k][(dark>0)&(faixa>0)]) for k in range(3)],np.float32)
claro=(1-cv2.dilate(dark.astype(np.uint8),np.ones((3,3),np.uint8))).astype(np.float32)
tec=cv2.GaussianBlur(out*claro[...,None],(0,0),3.0)/np.maximum(cv2.GaussianBlur(claro,(0,0),3.0),1e-3)[...,None]
al=cv2.GaussianBlur(lisa,(0,0),0.7)[...,None]
liso=tec*(1-al)+preto*al
# aplica so nos pixels que mudaram de lado ou na transicao
mud=cv2.GaussianBlur(cv2.dilate((np.abs(lisa-dark)>0).astype(np.uint8),np.ones((5,5),np.uint8)).astype(np.float32),(0,0),1.0)*faixa
out2=np.clip(out*(1-mud[...,None])+liso*mud[...,None]+0.5,0,255).astype(np.uint8)
Image.fromarray(out2).save(dest); im=Image.fromarray(out2); im.save(S+'111439_frente_final_prev.jpg',quality=95)
z=Image.new('RGB',(1800,600),'white')
for i,box in enumerate([(120,850,620,1350),(1250,1150,1750,1650),(550,1050,1050,1550)]): z.paste(im.crop(box).resize((600,600),Image.LANCZOS),(i*600,0))
z.save(S+'111439_bordas.jpg',quality=95)
