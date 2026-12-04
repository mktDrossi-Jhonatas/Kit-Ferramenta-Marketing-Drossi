import sys
from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype('arialbd.ttf',34);im=Image.new('RGB',(3200,1700),'white');d=ImageDraw.Draw(im)
for k,c in enumerate(['Bege','Whisky','Camel','Nozes','Branco','Preto','Verde']):
    x,y=k%4*800,k//4*850
    d.text((x+16,y+6),c,font=F,fill='black');im.paste(Image.open(f'previas/{c}_ambiente.jpg').resize((794,794),Image.LANCZOS),(x+3,y+50))
im.save(sys.argv[1],quality=92)
