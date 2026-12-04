from PIL import Image
im=Image.new('RGB',(1600,400),'white')
for k,(c,b) in enumerate([('Bege',(1660,1080,1740,1160)),('Preto',(1660,1080,1740,1160)),('Bege',(340,1220,440,1300)),('Preto',(340,1220,440,1300))]):
    im.paste(Image.open(f'previas/{c}_frente45.jpg').crop(b).resize((400,400 if k<2 else 320),Image.NEAREST),(k*400,0))
im.save('previas/z.png')
