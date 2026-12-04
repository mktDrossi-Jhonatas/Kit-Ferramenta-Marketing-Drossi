import json,glob
from PIL import Image, ImageDraw, ImageFont, ImageOps
A=glob.glob('W:/2026/Corre*/_site/Marisa/111439 *')[0].replace(chr(92),'/')+'/'
R=json.load(open('todas.json')); S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/k111439/'
G=ImageFont.truetype('arial.ttf',23); cores=['Bege','Cinza','Grafite','Mostarda','Off White','Pistache','Terra','Verde']
z=Image.new('RGB',(2000,2100),'white'); D=ImageDraw.Draw(z)
for k,c in enumerate(cores):
    x=(k%4)*500
    for j,t in enumerate(['frente45','costas45']):
        y=(k//4)*1050+j*525; D.text((x+10,y+4),c+' '+t[:6],font=G,fill='black'); z.paste(ImageOps.contain(Image.open(A+R[c+'|'+t]).convert('RGB'),(495,495)),(x,y+28))
z.save(S+'111439_cores.jpg',quality=92)
