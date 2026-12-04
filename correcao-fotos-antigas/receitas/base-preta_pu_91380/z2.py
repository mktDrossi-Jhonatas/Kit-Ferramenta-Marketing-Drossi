from PIL import Image
im=Image.new('RGB',(1600,900),'white')
for k,c in enumerate(['Preto','Verde','Whisky']):
    for j,(t,b) in enumerate([('frente45',(330,1200,430,1275)),('frente45',(1230,1420,1330,1495)),('costas45',(200,1070,300,1145)),('costas45',(1360,1310,1460,1385))]):
        im.paste(Image.open(f'previas/{c}_{t}.jpg').crop(b).resize((400,300),Image.NEAREST),(j*400,k*300))
im.save('previas/z2.png')
