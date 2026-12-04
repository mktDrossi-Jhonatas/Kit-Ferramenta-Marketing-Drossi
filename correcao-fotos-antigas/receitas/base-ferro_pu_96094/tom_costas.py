# acerta o Bege PU da IA ao tom do Bege PU aprovado (91467), so no estofado (mascara da 96222). Local.
import glob,sys,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
M='W:/2026/Dmov/Corre*Fotos/Marisa/'
d=lambda r,f:np.array(Image.open(glob.glob(M+r+' *')[0]+'/_novas/'+f).convert('RGB').resize((2048,2048),Image.LANCZOS),np.float32)
m=np.array(Image.open('../../data/mascaras/marisa-25___novas_Bege_costas45_2k_3pMntm_banco_v1.jpg.png').convert('L').resize((2048,2048)),np.float32)/255
mr=np.array(Image.open('../base-x_pu_91467/previas/m92020_costas45.png').convert('L').resize((2048,2048)),np.float32)/255
ia=np.array(Image.open(glob.glob('ia/Bege_costas45_*.png')[0]).convert('RGB').resize((2048,2048),Image.LANCZOS),np.float32)
lab=lambda x:cv2.cvtColor((x/255).astype(np.float32),cv2.COLOR_RGB2LAB)
ref=np.median(lab(d('91467','Bege_costas45_base-x_v1.png'))[cv2.erode((mr>.9).astype(np.uint8),np.ones((9,9)))>0],0)
L=lab(ia);E=cv2.erode((m>.9).astype(np.uint8),np.ones((9,9)))>0;md=np.median(L[E],0);print('ref',ref.round(1),'ia',md.round(1))
n=L.copy();peso=np.clip(L[...,0]/md[0],0,1.1)
n[...,0]+=np.clip(ref[0]-md[0],-6,6)*peso*np.clip((99-L[...,0])/15,0,1)*.8
n[...,1]+=(ref[1]-md[1]);n[...,2]+=(ref[2]-md[2])
novo=np.clip(cv2.cvtColor(n.astype(np.float32),cv2.COLOR_LAB2RGB),0,1)*255
# so troca a cor onde ha estofado: pes pretos e fundo ficam como na foto da IA
al=cv2.GaussianBlur(m,(0,0),.7)*np.clip((L[...,0]-22)/20,0,1)
o=ia*(1-al[...,None])+novo*al[...,None]
Image.fromarray(np.uint8(o.clip(0,255)+.5)).save('previas/Bege_costas45.jpg',quality=95,subsampling=0)
F=ImageFont.truetype('arialbd.ttf',34);g=Image.new('RGB',(2700,960),'white');D=ImageDraw.Draw(g)
for k,(t,a) in enumerate((('96222 suede (origem)',d('96222','Bege_costas45_2k_3pMntm_banco_v1.jpg')),('96094 PU (nova)',o),('91467 PU (referencia de cor)',d('91467','Bege_costas45_base-x_v1.png')))):
    g.paste(Image.fromarray(np.uint8(a.clip(0,255))).resize((900,900),Image.LANCZOS),(k*900,60));D.text((k*900+20,12),t,fill='black',font=F)
g.save(sys.argv[1],quality=92)
Image.fromarray(np.uint8(o.clip(0,255))).crop((1000,850,1900,1600)).save('previas/zoom.jpg',quality=93)
g=Image.new('RGB',(2700,960),'white');D=ImageDraw.Draw(g)
for k,(t,a) in enumerate((('96222 suede (origem)',d('96222','Bege_costas45_2k_3pMntm_banco_v1.jpg')),('96094 PU costas (nova)',o),('96094 frente (aprovada)',np.array(Image.open('previas/Bege_frente45.jpg'),np.float32)))):
    g.paste(Image.fromarray(np.uint8(a.clip(0,255))).resize((900,900),Image.LANCZOS),(k*900,60));D.text((k*900+20,12),t,fill='black',font=F)
g.save(sys.argv[1],quality=92)
