from PIL import Image,ImageDraw
S='C:/Users/USER/AppData/Local/Temp/claude/24e6ce73db33f066/58790aa4-2b5c-4086-ac1d-2a88d482fac1/scratchpad/'
out=Image.new('RGB',(2400,2400),'white')
for i,(c,t) in enumerate([('Bege','frente45'),('Preto','frente45'),('Whisky','frente45'),('Preto','costas45')]):
    im=Image.open(f'previas/{c}_{t}.jpg').crop((200,550,1000,1350)).resize((1200,1200),1)
    out.paste(im,((i%2)*1200,(i//2)*1200)); ImageDraw.Draw(out).text(((i%2)*1200+10,(i//2)*1200+10),c+' '+t,fill=(255,0,0))
out.save(S+'889_zoom.jpg',quality=92)
