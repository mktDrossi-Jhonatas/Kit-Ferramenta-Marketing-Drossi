# ambientes 111439: sala com base industrial (nova) + estofado das 8 cores JA APROVADAS na 112056, pela mascara dela. Gratis.
import glob,numpy as np,cv2
from PIL import Image, ImageDraw, ImageFont
def d(p): return glob.glob('W:/2026/Corre*/_site/Marisa/'+p)[0].replace(chr(92),'/')
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/k111439/'
rgb=lambda p:np.array(Image.open(p).convert('RGB'),np.float32)
n=rgb(open('saida_GrafiteBase.txt',encoding='utf-8').read().strip()); H,W=n.shape[:2]
m=np.array(Image.open('../ambiente_padrao_112056/masc_amb_suave.png').convert('L').resize((W,H)),np.float32)/255
A=d('112056 *')+'/_novas/'
cores=['Bege','Cinza','Grafite','Mostarda','Off White','Pistache','Terra','Verde']
for c in cores:
    o=rgb(A+c.replace(' ','-')+'_ambiente_sala_v1.jpg')
    out=np.clip(n*(1-m[...,None])+o*m[...,None]+0.5,0,255).astype(np.uint8)
    Image.fromarray(out).save(f'prev_{c}.jpg',quality=95,subsampling=0)
G=ImageFont.truetype('arial.ttf',30); z=Image.new('RGB',(2800,1520),'white'); D=ImageDraw.Draw(z)
q=Image.new('RGB',(2400,1200),'white'); Q=ImageDraw.Draw(q)
for k,c in enumerate(cores):
    im=Image.open(f'prev_{c}.jpg'); x,y=(k%4)*700,(k//4)*760; z.paste(im.resize((690,690),Image.LANCZOS),(x+5,y+55)); D.text((x+14,y+12),c,font=G,fill='black')
    q.paste(im.crop((460,1350,1060,1850)).resize((600,500),Image.LANCZOS),((k%4)*600,(k//4)*600+60)); Q.text(((k%4)*600+10,(k//4)*600+14),c,font=G,fill='black')
z.save(S+'111439_ambientes.jpg',quality=93); q.save(S+'111439_ambientes_zoom.jpg',quality=95)
