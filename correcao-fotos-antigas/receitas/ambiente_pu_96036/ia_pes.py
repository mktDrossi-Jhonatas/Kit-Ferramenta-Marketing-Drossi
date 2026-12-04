# pes dourados da geracao IA levados para os ambientes aprovados da 96094 (estofado intacto). Rodar depois de ouro.py (usa previas/masc.png)
import glob,sys,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
M='W:/2026/Dmov/Corre*Fotos/Marisa/'
d_=lambda r:glob.glob(M+r+' *')[0]+'/_novas/'
rd=lambda p:np.array(Image.open(p).convert('RGB').resize((2048,2048),Image.LANCZOS),np.float32)
W0=rd(d_('96094')+'Whisky_ambiente_pe-ferro_v1.jpg')
ia=rd(glob.glob(d_('96036')+'Whisky_ambiente_2k_sala_*_v1.png')[0])
g=lambda i:cv2.cvtColor(i/255,cv2.COLOR_RGB2GRAY)
fora=np.full((2048,2048),255,np.uint8);fora[950:1800,720:1600]=0;fora[:300]=0
w=np.eye(2,3,dtype=np.float32)
cc,w=cv2.findTransformECC(g(W0),g(ia),w,cv2.MOTION_AFFINE,(3,100,1e-6),fora,5)
print('ecc',round(cc,4),np.round(w,3).tolist())
ia=cv2.warpAffine(ia,w,(2048,2048),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
m=np.array(Image.open('previas/masc.png'),np.float32)/255
# area dos pes na IA: dourado (saturado) ou escuro, junto da mascara antiga
perto=cv2.dilate(np.uint8(m>.5),np.ones((11,11)))
lab=cv2.cvtColor(np.float32(ia/255),cv2.COLOR_RGB2LAB)
dif=np.abs(cv2.GaussianBlur(ia,(0,0),1)-cv2.GaussianBlur(W0,(0,0),1)).max(-1)
p=np.uint8(perto&((dif>22)|(m>.5)))
p=cv2.morphologyEx(p,cv2.MORPH_CLOSE,np.ones((5,5)))
# nas outras cores, recorte justo junto ao estofado (senao fica um filete cor de Whisky)
pj=p.copy();pj[1330:1640]=cv2.erode(p,np.ones((5,5)))[1330:1640]
al=cv2.GaussianBlur(pj.astype(np.float32),(0,0),.7)[...,None]
CS=['Bege','Whisky','Camel','Nozes','Branco','Preto','Verde']
z=Image.new('RGB',(3200,1660),'white');d=ImageDraw.Draw(z);F=ImageFont.truetype('arialbd.ttf',30)
q=Image.new('RGB',(1500,1760),'white')
for j,c in enumerate(CS):
    A=rd(d_('96094')+f'{c}_ambiente_pe-ferro_v1.jpg')
    o=A*(1-al)+ia*al
    if c in('Whisky','Nozes'):   # mesma cor: entra a regiao inteira dos pes
        r=cv2.GaussianBlur(cv2.dilate(p,np.ones((25,25))).astype(np.float32),(0,0),5)[...,None];o=A*(1-r)+ia*r
    im=Image.fromarray(np.uint8(np.clip(o+.5,0,255)));im.save(f'previas/{c}_ambiente_pe-dourado_v1.jpg',quality=95,subsampling=0)
    z.paste(im.resize((790,790),Image.LANCZOS),(j%4*800+5,j//4*830+38));d.text((j%4*800+10,j//4*830+3),c,fill='black',font=F)
    if c in('Whisky','Preto'): q.paste(im.crop((780,1350,1530,1790)).resize((1500,880),Image.LANCZOS),(0,0 if c=='Whisky' else 880))
z.save(sys.argv[1]+'/96036_ambiente.jpg',quality=93);q.save(sys.argv[1]+'/zoom.jpg',quality=93)
