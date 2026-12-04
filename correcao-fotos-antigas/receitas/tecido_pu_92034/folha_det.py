import glob
from PIL import Image, ImageOps
d=glob.glob('W:/2026/Corre*/_site/Marisa/92034 *')[0].replace(chr(92),'/')+'/_final/'
fs=['detalhe_Bege_2','detalhe_Branco','detalhe_Preto_3','detalhe_Verde_2','detalhe_Whisky','detalhe_Camel_2']
z=Image.new('RGB',(1800,1200),(120,120,120))
for i,f in enumerate(fs): z.paste(ImageOps.contain(Image.open(d+f+'.png').convert('RGB'),(596,596)),((i%3)*600+2,(i//3)*600+2))
z.save('C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/k92034/92034_detalhes.jpg',quality=93)
