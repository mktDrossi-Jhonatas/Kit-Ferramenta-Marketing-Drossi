from PIL import Image
import numpy as np
m=Image.open('../../data/mascaras/marisa-25___novas_Bege_frente45_2k_XHQmcx_banco_v2.jpg.png').convert('L').resize((2048,2048)).convert('RGB')
g=Image.new('RGB',(1800,600),'white')
for i,a in enumerate((Image.open('previas/Bege_frente45.jpg'),m,Image.open('previas/Whisky_frente45.jpg'))):g.paste(a.crop((700,640,900,840)).resize((600,600),Image.LANCZOS),(i*600,0))
g.save('previas/gap.jpg')
