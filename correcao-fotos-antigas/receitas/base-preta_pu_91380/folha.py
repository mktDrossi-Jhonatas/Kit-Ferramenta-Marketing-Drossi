import sys
from PIL import Image,ImageDraw,ImageFont
CS=['Bege','Whisky','Camel','Nozes','Branco','Preto','Verde']
F=ImageFont.truetype('arialbd.ttf',34);S=600
im=Image.new('RGB',(4*S,4*S+4*50),'white');d=ImageDraw.Draw(im)
# duas colunas de cores; cada cor = frente + costas lado a lado
for k,c in enumerate(CS):
    x,y=(k%2)*2*S,(k//2)*(S+50)
    d.text((x+20,y+8),c,font=F,fill='black')
    for j,t in enumerate(('frente45','costas45')):
        im.paste(Image.open(f'previas/{c}_{t}.jpg').resize((S,S),Image.LANCZOS),(x+j*S,y+50))
    d.rectangle((x,y,x+2*S-1,y+S+49),outline=(190,190,190),width=2)
im.save(sys.argv[1],quality=92)
