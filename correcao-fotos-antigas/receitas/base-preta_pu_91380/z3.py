import glob
from PIL import Image
D=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/60477 *')[0]+'/_novas/'
im=Image.new('RGB',(1500,450),'white')
for k,p in enumerate(['previas/Bege_frente45.jpg',D+'Bege_frente45_base-preta_v1.jpg','previas/Preto_frente45.jpg']):
    im.paste(Image.open(p).convert('RGB').resize((2048,2048)).crop((860,1340,985,1452)).resize((500,448),Image.NEAREST),(k*500,0))
im.save('previas/z3.png')
