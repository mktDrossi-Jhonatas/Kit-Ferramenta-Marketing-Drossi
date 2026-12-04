# teste: o estofado PU (91467) encaixa no da 96222 (pe de ferro) com um ajuste afim?
import glob,numpy as np,cv2
from PIL import Image,ImageDraw
msk=lambda p:(np.array(Image.open(p).convert('L').resize((2048,2048)))>127).astype(np.uint8)
alvo={'frente45':msk('../../data/mascaras/marisa-25___novas_Bege_frente45_2k_XHQmcx_banco_v2.jpg.png'),'costas45':msk('../../data/mascaras/marisa-25___novas_Bege_costas45_2k_3pMntm_banco_v1.jpg.png')}
D=glob.glob('W:/2026/Dmov/Corre*/Marisa/96222 *')[0]+'/_novas/'
B={'frente45':'Bege_frente45_2k_XHQmcx_banco_v2.jpg','costas45':'Bege_costas45_2k_3pMntm_banco_v1.jpg'}
g=Image.new('RGB',(2000,1000),'white');dr=ImageDraw.Draw(g)
for k,t in enumerate(alvo):
    m=msk(f'../base-x_pu_91467/previas/m92020_{t}.png');a=alvo[t]
    def bb(x):
        y,xx=np.where(x);return xx.min(),y.min(),xx.max(),y.max()
    s,d=bb(m),bb(a)
    w=np.float32([[(d[2]-d[0])/(s[2]-s[0]),0,0],[0,(d[3]-d[1])/(s[3]-s[1]),0]]);w[0,2]=d[0]-w[0,0]*s[0];w[1,2]=d[1]-w[1,1]*s[1]
    r=cv2.warpAffine(m,w,(2048,2048))
    inv=cv2.invertAffineTransform(w)
    try:
        cc,inv=cv2.findTransformECC(a.astype(np.float32),m.astype(np.float32),inv.astype(np.float32),cv2.MOTION_AFFINE,(3,300,1e-7),None,5)
        r=cv2.warpAffine(m,inv,(2048,2048),flags=cv2.INTER_NEAREST|cv2.WARP_INVERSE_MAP)
    except cv2.error as e: print(e)
    print(t,'caixa 91467',s,'96222',d,'IoU',round(float((r&a).sum()/(r|a).sum()),3))
    o=np.array(Image.open(D+B[t]).convert('RGB').resize((2048,2048)))
    c1,_=cv2.findContours(r,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);cv2.drawContours(o,c1,-1,(255,0,0),5)
    g.paste(Image.fromarray(o).resize((1000,1000)),(k*1000,0))
g.save('previas/teste.jpg',quality=92)
