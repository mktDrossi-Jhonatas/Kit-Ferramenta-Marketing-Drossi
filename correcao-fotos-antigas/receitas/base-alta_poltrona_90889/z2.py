from PIL import Image, ImageDraw, ImageFont
import glob
S='C:/Users/USER/AppData/Local/Temp/claude/24e6ce73db33f066/58790aa4-2b5c-4086-ac1d-2a88d482fac1/scratchpad/'
p=glob.glob('W:/2026/Dmov/*/Marisa/90889*/_novas/Bege_frente45_pe-ferro-alta_branco_v4.png')[0]
im=Image.open(p).convert('RGB')
f=ImageFont.truetype('arial.ttf',34)
s=Image.new('RGB',(2100,1500),(200,205,215)); s.paste(im.resize((1500,1500),1),(0,0))
for i,b in enumerate([(850,1000,1450,1500),(250,500,850,1000),(1300,1640,1700,2040)]):
    s.paste(im.crop(b).resize((592,496),1),(1508,i*502))
ImageDraw.Draw(s).text((20,15),'90889 · Bege · frente 45°',font=f,fill=0)
s.save(S+'90889_frente_v2_final.jpg',quality=92)
print([im.getpixel(q) for q in [(3,3),(2044,3),(3,2044),(2044,2044)]])
