import glob,numpy as np
from PIL import Image,ImageDraw
s=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/60477 *')[0]+'/Bege/'
L=[('previas/ia_Bege_frente45.png',(280,1040,740,1500)),('previas/ia_Bege_frente45.png',(1500,1040,1740,1500)),('previas/ia_Bege_frente45.png',(300,1420,900,1700)),('previas/ia_Bege_frente45.png',(1150,1450,1450,1900)),
   ('previas/ia_Bege_costas45.png',(180,1040,640,1500)),('previas/ia_Bege_costas45.png',(1500,1040,1960,1500)),('previas/ia_Bege_costas45.png',(780,1250,1200,1900)),('previas/ia_Bege_costas45.png',(280,1500,900,1750))]
im=Image.new('RGB',(2400,1800),'white')
for k,(p,b) in enumerate(L):
    c=Image.open(p).crop(b);r=min(600/c.width,600/c.height);im.paste(c.resize((int(c.width*r),int(c.height*r)),Image.LANCZOS),(k%4*600,k//4*600))
for k,f in enumerate((s+'foto_02.jpg',s+'foto_07.jpg')):
    c=Image.open(f).convert('RGB');r=min(600/c.width,600/c.height);im.paste(c.resize((int(c.width*r),int(c.height*r)),Image.LANCZOS),(k*600,1200))
im.save('previas/ia_zoom.jpg',quality=93)
