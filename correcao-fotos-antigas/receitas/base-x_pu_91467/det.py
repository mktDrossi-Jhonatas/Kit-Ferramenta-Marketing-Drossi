import glob,shutil
from PIL import Image
F=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/91467 *')[0]+'/_final/'
N=['detalhe_Bege_3']+['detalhe_%s_2'%c for c in ['Whisky','Camel','Nozes','Branco','Preto','Verde']]
im=Image.new('RGB',(2800,1400),'white')
for k,n in enumerate(N):
    im.paste(Image.open(F+n+'.png').convert('RGB').resize((700,700),Image.LANCZOS),(k%4*700,k//4*700))
    shutil.copyfile(F+n+'.png',f'previas/{n}.png')
im.save('previas/grade_detalhes.jpg',quality=92)
