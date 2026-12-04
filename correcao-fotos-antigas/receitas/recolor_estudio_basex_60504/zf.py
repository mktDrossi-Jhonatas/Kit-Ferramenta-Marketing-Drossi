import json,glob,numpy as np,sys
from PIL import Image
d=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/60464 *')[0]+'/'
R=json.load(open('rec.json'))
a=Image.open(d+R['Preto|costas45']).convert('RGB').resize((2048,2048))
z=Image.new('RGB',(1600,800))
for i,(x,y) in enumerate([(260,470),(380,478),(480,495),(560,505),(1250,200),(1600,195),(1900,500),(1990,520)]):
    z.paste(a.crop((x-50,y-50,x+50,y+50)).resize((400,400),Image.NEAREST),(i%4*400,i//4*400))
z.save('C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/e59702d1-136f-4096-baae-953b2a32fd85/scratchpad/zf.png')
