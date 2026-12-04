import glob,numpy as np
from PIL import Image
D=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/90003 *')[0]+'/_novas/'
ims=[]
for t,mk,f in (('frente45','Bege_frente45_2k_xN9FfD_banco_v2.jpg','Bege_frente45_2k_xN9FfD_banco_v2.jpg'),('costas45','Bege_costas45_2k_fLjoWK_banco_v1.jpg','Bege_costas45_2k_fLjoWK_banco_v1.jpg')):
    a=np.array(Image.open(f'../../data/mascaras/marisa-28___novas_{mk}.png').convert('L').resize((2048,2048)))>127
    b=np.array(Image.open(f'../base-x_pu_91467/previas/m92020_{t}.png'))>127
    bx=lambda m:(int(np.where(m)[1].min()),int(np.where(m)[0].min()),int(np.where(m)[1].max()),int(np.where(m)[0].max()))
    print(t,'IoU',round((a&b).sum()/(a|b).sum(),3),'90003',bx(a),'PU',bx(b))
    o=np.array(Image.open(D+f).convert('RGB').resize((2048,2048)),np.float32)
    o[a&~b]=o[a&~b]*.3+np.float32([255,0,0])*.7;o[b&~a]=o[b&~a]*.3+np.float32([0,0,255])*.7
    ims.append(Image.fromarray(np.uint8(o)).resize((1000,1000)))
c=Image.new('RGB',(2000,1000));[c.paste(i,(k*1000,0)) for k,i in enumerate(ims)];c.save('previas/geo.jpg')
