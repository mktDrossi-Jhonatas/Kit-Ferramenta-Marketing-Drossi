import glob,numpy as np,cv2
from PIL import Image, ImageDraw, ImageFont
def d(p): return glob.glob('W:/2026/Corre*/_site/Marisa/'+p)[0].replace(chr(92),'/')
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/k111439/'
o=Image.open(d('112056 *')+'/_novas/Grafite_ambiente_sala_v1.jpg').convert('RGB'); n=Image.open(open('saida_GrafiteBase.txt',encoding='utf-8').read().strip()).convert('RGB')
print(o.size,n.size); n=n.resize(o.size,Image.LANCZOS)
a=np.array(o.convert('L'),np.float32); b=np.array(n.convert('L'),np.float32)
(dx,dy),_=cv2.phaseCorrelate(a[:900,:],b[:900,:]); print('desloc sala',round(dx,2),round(dy,2),'dif topo',round(float(np.abs(a-b)[:900].mean()),2))
G=ImageFont.truetype('arial.ttf',30); z=Image.new('RGB',(1810,950),'white'); D=ImageDraw.Draw(z)
z.paste(n.resize((900,900),Image.LANCZOS),(0,45)); z.paste(o.resize((900,900),Image.LANCZOS),(910,45)); D.text((12,8),'NOVO: base industrial',font=G,fill='black'); D.text((920,8),'112056 aprovada (origem)',font=G,fill='black'); z.save(S+'amb_base.jpg',quality=93)
n.crop((450,800,1650,1700)).save(S+'amb_base_zoom.jpg',quality=94)
