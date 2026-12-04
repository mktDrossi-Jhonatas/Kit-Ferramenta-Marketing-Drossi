import glob,json,sys,numpy as np,cv2
from PIL import Image, ImageDraw, ImageFont, ImageOps
def d(p): return glob.glob('W:/2026/Corre*/_site/'+p)[0].replace(chr(92),'/')
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/k92034/'
A=d('Marisa/92034 *')+'/'; E=d('Elisa/125308 *')+'/_novas/'; G=ImageFont.truetype('arial.ttf',28)
n=sorted(glob.glob(A+'_novas/Whisky_*_aberto_*.png'))
fr=[p for p in n if 'frente' in p][-1]; co=[p for p in n if 'costas' in p]
F=json.load(open('fontes.json'))
col=[('NOVO Whisky frente',fr)]+([('NOVO Whisky costas',co[-1])] if co else [])+[('Bege aprovado (origem)',A+F['frente45']),('125308 Whisky aprovado',E+'Whisky_frente45_aberto_runugqvdL_1_v1.png'),('92034 Whisky site',A+'Whisky/foto_02.jpg'),('92034 Nozes site',A+'Nozes/foto_01.jpg')]
z=Image.new('RGB',(3*700,2*750),'white'); D=ImageDraw.Draw(z)
for i,(t,f) in enumerate(col):
    x,y=(i%3)*700,(i//3)*750; D.text((x+10,y+8),t,font=G,fill='black'); z.paste(ImageOps.contain(Image.open(f).convert('RGB'),(690,690)),(x+5,y+50))
    l=cv2.cvtColor(np.array(Image.open(f).convert('RGB'),np.float32)/255,cv2.COLOR_RGB2LAB).reshape(-1,3); s=l[(np.hypot(l[:,1],l[:,2])>18)&(l[:,0]>15)&(l[:,0]<90)]
    if len(s)>5000: print(t,np.round(np.median(s,0),1))
z.save(S+'92034_whisky.jpg',quality=93)
Image.open(fr).convert('RGB').crop((300,250,900,700)).resize((1600,1200),Image.LANCZOS).save(S+'92034_whisky_zoom.jpg',quality=93)
