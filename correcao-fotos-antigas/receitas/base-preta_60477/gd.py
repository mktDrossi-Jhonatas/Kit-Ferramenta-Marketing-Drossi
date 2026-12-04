import glob,json,urllib.request
from PIL import Image,ImageDraw
D=glob.glob('W:/2026/Dmov/Corre*/Marisa/60477 *')[0]+'/_final/'
F=['Bege_2','Azul_Marinho','Cinza','Grafite','Marrom','Marrom_Rato','Preto']
im=Image.new('RGB',(2800,1440),'white');d=ImageDraw.Draw(im)
for k,f in enumerate(F):
    i=Image.open(D+f'detalhe_{f}.png').convert('RGB');i.thumbnail((700,700));im.paste(i,(k%4*700,k//4*720+20));d.text((k%4*700+8,k//4*720+6),f,fill='black')
im.save('previas/grade_detalhes.jpg',quality=93)
