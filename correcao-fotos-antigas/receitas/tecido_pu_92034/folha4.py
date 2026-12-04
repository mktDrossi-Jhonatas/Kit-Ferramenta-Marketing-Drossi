import glob,json,numpy as np,cv2
from PIL import Image, ImageDraw, ImageFont, ImageOps
def d(p): return glob.glob('W:/2026/Corre*/_site/'+p)[0].replace(chr(92),'/')
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/k92034/'
A=d('Marisa/92034 *')+'/'; E=d('Elisa/125308 *')+'/_novas/'; G=ImageFont.truetype('arial.ttf',23)
R1=json.load(open('rec.json')); R2=json.load(open('whisky/rec.json')); F=json.load(open('fontes.json')); W=json.load(open('whisky/fontes.json'))
K=json.load(open('camel.json'))
def f(c,t): return A+F[t] if c=='Bege' else A+R1[c+'|'+t] if c=='Branco' else A+W[t] if c=='Whisky' else 'prev_'+K[c+'|'+t] if c=='Camel' else A+R2[c+'|'+t]
ref={'Branco':E+'Branco_frente45_recolor_rcmwtl_v1.jpg','Preto':E+'Preto_frente45_recolor_rcmwtl_v1.jpg','Verde':E+'Verde_frente45_recolor_rcmwtb_v1.jpg','Whisky':E+'Whisky_frente45_aberto_runugqvdL_1_v1.png','Bege':E+'Bege_frente45_aberto_runhrC8Ig_1_v1.png'}
cores=['Bege','Branco','Preto','Verde','Whisky','Camel']
z=Image.new('RGB',(6*500,4*525),'white'); D=ImageDraw.Draw(z)
for x,c in enumerate(cores):
    col=[(c+' frente',f(c,'frente45')),(c+' costas',f(c,'costas45')),(c+' site hoje',A+c+('/foto_01.jpg' if c in('Preto',) else '/foto_02.jpg')),('125308 aprovado',ref.get(c))]
    if c=='Branco': col[2]=('Branco site hoje',A+'Branco/foto_01.jpg')
    for y,(t,p) in enumerate(col):
        if p: D.text((x*500+10,y*525+4),t,font=G,fill='black'); z.paste(ImageOps.contain(Image.open(p).convert('RGB'),(495,495)),(x*500,y*525+28))
z.save(S+'92034_cores_v2.jpg',quality=92)
q=Image.new('RGB',(1600,1200),'white')
for i,c in enumerate(['Preto','Verde','Whisky','Camel']): q.paste(Image.open(f(c,'frente45')).convert('RGB').crop((300,250,900,700)).resize((800,600),Image.LANCZOS),((i%2)*800,(i//2)*600))
q.save(S+'92034_cores_v2_zoom.jpg',quality=93)
B=json.load(open('C:/Users/USER/Downloads/d Rossi · Studio_files/recolor-estofado/banco/banco_cores.json',encoding='utf-8'))['tecidos']['Corano']['cores']
for c in ['Preto','Verde']:
    for t in W:
        m=np.array(Image.open(f'whisky/m_{t}_suave.png').convert('L'))>230
        l=cv2.cvtColor(np.array(Image.open(f(c,t)).convert('RGB'),np.float32)/255,cv2.COLOR_RGB2LAB)
        print(c,t,np.round(np.median(l[m],0),1),'p99 L',round(float(np.percentile(l[m][:,0],99)),1),'banco',B[c]['bases']['PRETO']['perfil']['lab'])
