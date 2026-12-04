import json,glob
from PIL import Image,ImageDraw,ImageFont
d=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/90003 *')[0]+'/';F=json.load(open('fontes.json'))
A=json.load(open('ajc.json',encoding='utf-8'));G=json.load(open('ajf.json',encoding='utf-8'))
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/m90003/'
cores=['Bege','Azul Marinho','Cinza','Grafite','Marrom','Marrom Rato','Preto']
ft=ImageFont.truetype('arialbd.ttf',28);W=Image.new('RGB',(2*1410-10,4*740),(180,0,0));dr=ImageDraw.Draw(W)
for k,c in enumerate(cores):
    x,y=(k%2)*1410,(k//2)*740
    for j,p in enumerate((d+F['frente45'],d+F['costas45']) if c=='Bege' else (G[c],A[c])):
        W.paste(Image.open(p).convert('RGB').resize((700,700),Image.LANCZOS),(x+j*700,y+38))
    dr.text((x+8,y+4),c,fill='white',font=ft)
W.save(S+'90003_cores.jpg',quality=93)
Z=Image.new('RGB',(2010,1000),(255,0,0));co=Image.open(A['Preto']);fr=Image.open(G['Preto']);cz=Image.open(A['Azul Marinho'])
for k,(im,b) in enumerate([(co,(820,150,1320,650)),(co,(1300,150,1800,650)),(fr,(260,600,760,1100)),(fr,(850,950,1350,1450)),(cz,(820,150,1320,650)),(co,(150,420,650,920)),(co,(900,1000,1400,1500)),(fr,(1350,850,1850,1350))]):
    Z.paste(im.crop(b),((k%4)*503,(k//4)*500))
Z.save(S+'zoom.jpg',quality=95)
