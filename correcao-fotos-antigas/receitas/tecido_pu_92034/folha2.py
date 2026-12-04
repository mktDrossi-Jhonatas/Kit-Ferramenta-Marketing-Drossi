import glob,json
from PIL import Image, ImageDraw, ImageFont, ImageOps
def d(p): return glob.glob('W:/2026/Corre*/_site/'+p)[0].replace(chr(92),'/')
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/k92034/'
A=d('Marisa/92034 *')+'/'; R=json.load(open('rec.json')); G=ImageFont.truetype('arial.ttf',22)
E=d('Elisa/125308 *')+'/_novas/'
ref={'Preto':E+'Preto_frente45_recolor_rcmwtl_v1.jpg','Verde':E+'Verde_frente45_recolor_rcmwtb_v1.jpg','Whisky':E+'Whisky_frente45_aberto_runugqvdL_1_v1.png','Camel':None}
cores=['Preto','Verde','Whisky','Camel']; z=Image.new('RGB',(5*500,4*525),'white'); D=ImageDraw.Draw(z)
for y,c in enumerate(cores):
    col=[('liso (app)',A+R[c+'|frente45'] if c+'|frente45' in R else None),('COM BRILHO frente',f'prev_{c}_frente45_brilho.jpg'),('COM BRILHO costas',f'prev_{c}_costas45_brilho.jpg'),('125308 aprovado',ref[c]),('site hoje',A+c+'/foto_02.jpg')]
    for x,(t,f) in enumerate(col):
        D.text((x*500+10,y*525+4),c+' - '+t,font=G,fill='black')
        if f: z.paste(ImageOps.contain(Image.open(f).convert('RGB'),(495,495)),(x*500,y*525+28))
z.save(S+'92034_brilho.jpg',quality=92)
q=Image.new('RGB',(1600,1200),'white')
for i,c in enumerate(cores): q.paste(Image.open(f'prev_{c}_frente45_brilho.jpg').crop((300,250,900,700)).resize((800,600),Image.LANCZOS),((i%2)*800,(i//2)*600))
q.save(S+'92034_brilho_zoom.jpg',quality=93)
