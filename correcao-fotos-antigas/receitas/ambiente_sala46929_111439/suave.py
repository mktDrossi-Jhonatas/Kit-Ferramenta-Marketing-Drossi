# teste gratis: tecido do ambiente com grao fino e discreto (reduz o salpicado claro), mantendo luz e costuras
import glob,numpy as np,cv2
from PIL import Image, ImageDraw, ImageFont
def d(p): return glob.glob('W:/2026/Corre*/_site/Marisa/'+p)[0].replace(chr(92),'/')
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/k111439/'
n=np.array(Image.open(open('saida_Grafite.txt',encoding='utf-8').read().strip()).convert('RGB'),np.float32)/255
al=np.array(Image.open('masc_46929_suave.png').convert('L'),np.float32)/255
L=cv2.cvtColor(n,cv2.COLOR_RGB2LAB)
base=cv2.bilateralFilter(L[...,0],17,7,5); det=L[...,0]-base
det2=np.where(det>0,2.0*np.tanh(det/6.0),2.6*np.tanh(det/5.0))*0.8
m=(al>0.99).astype(np.float32)
o=L.copy(); o[...,0]=base+det2
# tom neutro do estudio (tira o oliva da luz quente), so um pouco
o[...,1]=L[...,1]*0.6+0.35; o[...,2]=L[...,2]*0.45
r=np.clip(cv2.cvtColor(o,cv2.COLOR_LAB2RGB),0,1)
out=n+al[...,None]*(r-n); Image.fromarray(np.round(out*255).astype(np.uint8)).save('prev_Grafite_suave.jpg',quality=95)
G=ImageFont.truetype('arial.ttf',28)
apr=sorted(glob.glob(d('112056 *')+'/_novas/Grafite_ambiente_sala_2k_*.png'))[-1]
st=d('111439 *')+'/_novas/Grafite_frente45_recolor_rcmx3o_v1.jpg'
fs=[('1. Atual (reprovado)',Image.open(open('saida_Grafite.txt',encoding='utf-8').read().strip()),(750,1150,1150,1450)),('2. Teste grátis: grão suave',Image.open('prev_Grafite_suave.jpg'),(750,1150,1150,1450)),('3. 112056 ambiente aprovado',Image.open(apr),(750,1150,1150,1450)),('4. Estúdio 111439',Image.open(st),(700,850,1100,1150))]
z=Image.new('RGB',(1620,1260),'white'); D=ImageDraw.Draw(z)
for i,(t,im,box) in enumerate(fs):
    x,y=(i%2)*810,(i//2)*630; D.text((x+8,y+4),t,font=G,fill='black'); z.paste(im.convert('RGB').crop(box).resize((800,600),Image.LANCZOS),(x+5,y+36))
z.save(S+'tecido_comparar.jpg',quality=95)
w=Image.new('RGB',(1810,900),'white'); w.paste(Image.open('prev_Grafite_suave.jpg').resize((900,900),Image.LANCZOS),(0,0)); w.paste(Image.open(apr).convert('RGB').resize((900,900),Image.LANCZOS),(910,0)); w.save(S+'amb_suave.jpg',quality=93)
