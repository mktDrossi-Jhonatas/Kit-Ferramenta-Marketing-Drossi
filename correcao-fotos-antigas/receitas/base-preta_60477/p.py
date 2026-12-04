import glob
from PIL import Image
D=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/60464 *')[0]+'/_novas/'
im=Image.new('RGB',(1500,500),'white')
for k,f in enumerate((D+'Bege_frente45_base-corrigida_v3.png','previas/ia_bruta_frente45.png','previas/ia_Bege_frente45.png')):
    im.paste(Image.open(f).convert('RGB').crop((320,1225,390,1295)).resize((500,500),Image.NEAREST),(k*500,0))
im.save('previas/pinta.png')
