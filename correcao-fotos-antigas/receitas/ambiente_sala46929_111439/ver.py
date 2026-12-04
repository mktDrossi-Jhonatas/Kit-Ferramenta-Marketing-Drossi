import glob,sys,numpy as np,cv2
from PIL import Image, ImageDraw, ImageFont, ImageOps
def d(p): return glob.glob('W:/2026/Corre*/_site/Marisa/'+p)[0].replace(chr(92),'/')
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/k111439/'
cor=sys.argv[1]; n=open(f'saida_{cor}.txt',encoding='utf-8').read().strip()
g=d('46929 */_novas/Grafite_ambiente_2k_sala_fLr55S_v1.png')
st=d('111439 */_novas/'+({'Grafite':'Grafite_frente45_recolor_rcmx3o_v1.jpg','Bege':'Bege_frente45_base112056_v2.png'}[cor]))
a=np.array(Image.open(g).convert('RGB')); b=np.array(Image.open(n).convert('RGB').resize((a.shape[1],a.shape[0])))
ga=cv2.cvtColor(a,cv2.COLOR_RGB2GRAY).astype(np.float32); gb=cv2.cvtColor(b,cv2.COLOR_RGB2GRAY).astype(np.float32)
(dx,dy),_=cv2.phaseCorrelate(ga[1000:,:],gb[1000:,:]); print('deslocamento',round(dx,2),round(dy,2),Image.open(n).size)
G=ImageFont.truetype('arial.ttf',30); z=Image.new('RGB',(2100,760),'white'); D=ImageDraw.Draw(z)
for i,(t,f) in enumerate([('NOVO ambiente '+cor,n),('46929 sala aprovada',g),('111439 estúdio '+cor,st)]):
    z.paste(ImageOps.contain(Image.open(f).convert('RGB'),(690,690)),(i*700+5,55)); D.text((i*700+14,12),t,font=G,fill='black')
z.save(S+'amb_%s.jpg'%cor,quality=93)
Image.fromarray(b[850:1600,450:1650]).save(S+'amb_%s_zoom.jpg'%cor,quality=94)
m=np.array(Image.open('masc_46929_suave.png').convert('L')); ov=b.copy(); c,_=cv2.findContours((m>127).astype(np.uint8),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE); cv2.drawContours(ov,c,-1,(0,255,0),1)
Image.fromarray(ov[850:1600,450:1650]).resize((1800,1125),Image.LANCZOS).save(S+'amb_%s_mascara.jpg'%cor,quality=94)
