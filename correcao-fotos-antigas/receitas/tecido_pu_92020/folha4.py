import glob,json
from PIL import Image, ImageDraw, ImageFont, ImageOps
def d(p): return glob.glob('W:/2026/Corre*/_site/Marisa/'+p+' *')[0].replace(chr(92),'/')+'/'
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/k92020/'
A=d('92020'); C=d('92034')+'_novas/'; G=ImageFont.truetype('arial.ttf',23)
R1=json.load(open('rec.json')); R2=json.load(open('whisky/rec.json')); F=json.load(open('fontes.json')); W=json.load(open('whisky/fontes.json')); K=json.load(open('camel.json'))
def f(c,t): return A+F[t] if c=='Bege' else A+R1[c+'|'+t] if c=='Branco' else A+W[t] if c in('Whisky','Nozes') else 'prev_'+K[c+'|'+t] if c=='Camel' else A+R2[c+'|'+t]
ref={'Bege':'Bege_frente45_aberto_runJn0SNi_1_v1.png','Branco':'Branco_frente45_recolor_rcmx3l_v1.jpg','Preto':'Preto_frente45_recolor_rcmx3m_v1.jpg','Verde':'Verde_frente45_recolor_rcmx3m_v1.jpg','Whisky':'Whisky_frente45_aberto_runWmfndx_1_v1.png','Camel':'Camel_frente45_whisky_v2.jpg'}
cores=['Bege','Branco','Preto','Verde','Whisky','Camel']
z=Image.new('RGB',(6*500,3*525),'white'); D=ImageDraw.Draw(z)
for x,c in enumerate(cores):
    for y,(t,p) in enumerate([(c+' frente',f(c,'frente45')),(c+' costas',f(c,'costas45')),('92034 aprovado',C+ref[c])]):
        D.text((x*500+10,y*525+4),t,font=G,fill='black'); z.paste(ImageOps.contain(Image.open(p).convert('RGB'),(495,495)),(x*500,y*525+28))
z.save(S+'92020_cores.jpg',quality=92)
q=Image.new('RGB',(2400,1260),'white')
for i,c in enumerate(['Preto','Verde','Camel','Branco']):
    for j,t in enumerate(['frente45','costas45']): q.paste(Image.open(f(c,t)).convert('RGB').crop((130,80,894,680)).resize((600,471),Image.LANCZOS),(i*600,j*471))
q.crop((0,0,2400,942)).save(S+'92020_cores_zoom.jpg',quality=93)
