from PIL import Image,ImageDraw
C=['Azul-Marinho','Cinza','Grafite','Marrom','Marrom-Rato','Preto']
B={'frente45':[(310,1190,480,1300),(1310,1370,1480,1480),(1500,1280,1670,1390)],'costas45':[(300,1060,470,1170),(780,1240,950,1350),(1800,1090,1970,1200)]}
im=Image.new('RGB',(2400,6*260),'white')
for i,c in enumerate(C):
    k=0
    for t in B:
        s=Image.open(f'previas/60477_ia_{c}_{t}.jpg')
        for b in B[t]: im.paste(s.crop(b).resize((400,259),Image.LANCZOS),(k*400,i*260));k+=1
    ImageDraw.Draw(im).text((4,i*260+4),c,fill='red')
im.save('previas/bordas.png')
