from PIL import Image
S='C:/Users/USER/AppData/Local/Temp/claude/24e6ce73db33f066/58790aa4-2b5c-4086-ac1d-2a88d482fac1/scratchpad/'
Z=Image.new('RGB',(2400,1600),'red')
B=Image.open('previas/Branco.jpg');P=Image.open('previas/Preto.jpg')
for i,(im,b) in enumerate([(P,(700,1250,1100,1650)),(P,(1600,1300,2000,1700)),(B,(250,1220,650,1620)),(B,(1650,1050,2050,1450)),(B,(550,920,950,1320)),(P,(1050,1350,1450,1750))]):
    Z.paste(im.crop(b).resize((800,800),0),((i%3)*800,(i//3)*800))
Z.save(S+'889_amb_zoom2.jpg',quality=93)
