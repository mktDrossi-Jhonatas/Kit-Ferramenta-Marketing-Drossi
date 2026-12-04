from PIL import Image
im=Image.new('RGB',(1800,1100),'white')
for k,c in enumerate(['Bege','Preto']):
    im.paste(Image.open(f'previas/{c}_ambiente.jpg').crop((560,1050,1410,1760)).resize((900,752)),(k*900,0))
im.crop((0,0,1800,752)).save('previas/z4.jpg',quality=92)
