import glob,json,numpy as np,cv2
from PIL import Image, ImageDraw, ImageFont, ImageOps
def d(p): return glob.glob('W:/2026/Corre*/_site/'+p)[0].replace(chr(92),'/')
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/k92034/'
A=d('Marisa/92034 *')+'/'; R=json.load(open('rec.json')); F=json.load(open('fontes.json'))
G=ImageFont.truetype('arial.ttf',24)
banco=json.load(open('C:/Users/USER/Downloads/d Rossi · Studio_files/recolor-estofado/banco/banco_cores.json',encoding='utf-8'))['tecidos']['Corano']['cores']
def lab(f): return cv2.cvtColor(np.array(Image.open(f).convert('RGB'),np.float32)/255,cv2.COLOR_RGB2LAB)
M={t:cv2.erode(np.array(Image.open(f'm_{t}_suave.png').convert('L')),np.ones((5,5)))>200 for t in F}
def med(f,t): return np.round(np.median(lab(f)[M[t]],0),1)
cores=['Bege','Branco','Preto','Verde','Whisky']
S_=Image.new('RGB',(len(cores)*500,4*520),'white'); D=ImageDraw.Draw(S_)
for x,c in enumerate(cores):
    for y,t in enumerate(['frente45','costas45']):
        f=A+(F[t] if c=='Bege' else R[c+'|'+t]); site=A+c+'/'
        S_.paste(ImageOps.contain(Image.open(f).convert('RGB'),(495,495)),(x*500,y*1040+0+30)) if False else None
        S_.paste(ImageOps.contain(Image.open(f).convert('RGB'),(495,495)),(x*500,y*520+25)); D.text((x*500+10,y*520+4),c+' '+t,font=G,fill='black')
        print(c,t,med(f,t),'banco',banco[c]['bases']['PRETO']['perfil']['lab'])
    fs=sorted(glob.glob(A+c+'/*.jpg'))
    sf=A+c+('/foto_01.jpg' if c in('Preto',) else '/foto_02.jpg')
    S_.paste(ImageOps.contain(Image.open(sf).convert('RGB'),(495,495)),(x*500,2*520+25)); D.text((x*500+10,2*520+4),c+' site hoje',font=G,fill='black')
refs=[('125308 PU aprovado',d('Elisa/125308 *')+'/_novas/'+n) for n in ['Branco_frente45_recolor_rcmwtl_v1.jpg','Preto_frente45_recolor_rcmwtl_v1.jpg','Verde_frente45_recolor_rcmwtb_v1.jpg','Whisky_frente45_aberto_runugqvdL_1_v1.png']]
for k,(t,f) in enumerate(refs):
    x=k+1; S_.paste(ImageOps.contain(Image.open(f).convert('RGB'),(495,495)),(x*500,3*520+25)); D.text((x*500+10,3*520+4),t,font=G,fill='black')
S_.save(S+'92034_cores.jpg',quality=92)
f=[A+R[c+'|frente45'] for c in ['Branco','Preto','Verde','Whisky']]
z=Image.new('RGB',(1600,1200),'white')
for i,p in enumerate(f): z.paste(Image.open(p).convert('RGB').crop((300,250,900,700)).resize((800,600),Image.LANCZOS),((i%2)*800,(i//2)*600))
z.save(S+'92034_cores_zoom.jpg',quality=93)
