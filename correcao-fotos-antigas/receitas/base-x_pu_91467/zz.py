from PIL import Image
im=Image.new('RGB',(1600,800),'white')
for j,c in enumerate(['Branco','Bege']):
    a=Image.open(f'previas/{c}_frente45.jpg')
    for k,b in enumerate([(1160,1370,1240,1430),(1300,1400,1380,1460),(1290,1420,1370,1480),(560,1220,640,1280)]):
        im.paste(a.crop(b).resize((400,300),Image.NEAREST),(k*400,j*300))
im.crop((0,0,1600,600)).save('previas/zz.png')
