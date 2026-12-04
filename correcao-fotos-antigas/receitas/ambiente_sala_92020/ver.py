import glob,sys
from PIL import Image, ImageDraw, ImageFont, ImageOps
def d(p): return glob.glob('W:/2026/Corre*/_site/Marisa/'+p+' *')[0].replace(chr(92),'/')+'/_novas/'
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/k92020/'
cor=sys.argv[1]; n=open(f'saida_{cor}.txt',encoding='utf-8').read().strip(); G=ImageFont.truetype('arial.ttf',30)
st={'Whisky2':'Whisky_frente45_aberto_runs3GSCY_1_v1.png','Whisky':'Whisky_frente45_aberto_runs3GSCY_1_v1.png','Bege':'Bege_frente45_aberto_run5ONkQX_1_v1.png'}[cor]
z=Image.new('RGB',(2100,760),'white'); D=ImageDraw.Draw(z)
for i,(t,f) in enumerate([('NOVO ambiente 92020 '+cor,n),('92034 ambiente aprovado',d('92034')+cor.rstrip('2')+'_ambiente_sala_v1.jpg'),('92020 estúdio '+cor,d('92020')+st)]):
    z.paste(ImageOps.contain(Image.open(f).convert('RGB'),(690,690)),(i*700+5,55)); D.text((i*700+14,12),t,font=G,fill='black')
z.save(S+'amb_%s.jpg'%cor,quality=93)
im=Image.open(n).convert('RGB'); print(im.size); im.crop((450,750,1600,1750)).save(S+'amb_%s_zoom.jpg'%cor,quality=94)
