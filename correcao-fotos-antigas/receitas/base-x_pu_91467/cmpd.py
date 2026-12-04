import glob
from PIL import Image
M='W:/2026/Dmov/Corre*Fotos/Marisa/'
f=[glob.glob(M+'92020 *')[0]+'/_final/detalhe_Bege_4.png',glob.glob(M+'60464 *')[0]+'/_final/detalhe_Bege_2.png','previas/detalhe_Bege_2.png']
im=Image.new('RGB',(2400,800),'black')
for k,p in enumerate(f): im.paste(Image.open(p).convert('RGB').resize((796,796)),(k*802,2))
im.save('previas/cmp_det.jpg',quality=92)
