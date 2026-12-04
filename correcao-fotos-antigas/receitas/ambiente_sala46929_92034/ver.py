import glob,sys,numpy as np,cv2
from PIL import Image, ImageDraw, ImageFont, ImageOps
def d(p): return glob.glob('W:/2026/Corre*/_site/'+p)[0].replace(chr(92),'/')
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/k92034/'
cor=sys.argv[1]; A=d('Marisa/92034 *')
g=d('Marisa/46929 *')+'/_novas/Grafite_ambiente_2k_sala_fLr55S_v1.png'; n=open(f'saida_{cor}.txt',encoding='utf-8').read().strip()
st=A+'/_novas/'+({'Whisky':'Whisky_frente45_aberto_runWmfndx_1_v1.png','Bege':'Bege_frente45_aberto_runJn0SNi_1_v1.png'}[cor])
a=np.array(Image.open(g).convert('RGB')); b=np.array(Image.open(n).convert('RGB')); print(a.shape,b.shape)
b2=cv2.resize(b,(a.shape[1],a.shape[0]))
m=np.array(Image.open('masc_46929_suave.png').convert('L'))
fora=cv2.dilate((m>5).astype(np.uint8),np.ones((15,15)))==0
ga=cv2.cvtColor(a,cv2.COLOR_RGB2GRAY).astype(np.float32); gb=cv2.cvtColor(b2,cv2.COLOR_RGB2GRAY).astype(np.float32)
(dx,dy),_=cv2.phaseCorrelate(ga[1000:,:],gb[1000:,:]); print('deslocamento',round(dx,2),round(dy,2),'dif media fora do sofa',round(float(np.abs(ga-gb)[fora].mean()),2))
ov=b2.copy(); c,_=cv2.findContours((m>127).astype(np.uint8),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE); cv2.drawContours(ov,c,-1,(0,255,0),1)
Image.fromarray(ov[820:1600,450:1650]).resize((1800,1170),Image.LANCZOS).save(S+'amb_%s_mascara.jpg'%cor,quality=94)
G=ImageFont.truetype('arial.ttf',30); z=Image.new('RGB',(2100,760),'white'); D=ImageDraw.Draw(z)
for i,(t,f) in enumerate([('NOVO ambiente '+cor,n),('46929 sala aprovada',g),('92034 estúdio '+cor,st)]):
    z.paste(ImageOps.contain(Image.open(f).convert('RGB'),(690,690)),(i*700+5,55)); D.text((i*700+14,12),t,font=G,fill='black')
z.save(S+'amb_%s.jpg'%cor,quality=93)
Image.fromarray(b2[800:1620,450:1650]).save(S+'amb_%s_zoom.jpg'%cor,quality=94)
