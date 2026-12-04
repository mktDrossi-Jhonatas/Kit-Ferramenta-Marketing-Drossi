import glob,numpy as np,cv2
from PIL import Image, ImageDraw, ImageFont, ImageOps
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/k111439/'
def d(p): return glob.glob('W:/2026/Corre*/_site/Marisa/'+p)[0].replace(chr(92),'/')
G=ImageFont.truetype('arial.ttf',26)
n=d('111439 */_novas/Bege_frente45_base112056_v2.png'); o=d('112056 */_novas/Bege_frente45_2k_m1LpgZ_v1.png')
fs=[('NOVA 111439 frente Bege',n),('112056 aprovada (origem)',o),('92034 (referência da base)',d('92034 */_novas/Bege_frente45_aberto_runJn0SNi_1_v1.png'))]
z=Image.new('RGB',(2100,1360),'white'); D=ImageDraw.Draw(z)
for i,(t,f) in enumerate(fs):
    im=Image.open(f).convert('RGB').resize((2048,2048),Image.LANCZOS); D.text((i*700+12,10),t,font=G,fill='black'); z.paste(ImageOps.contain(im,(690,690)),(i*700+5,50))
    if i<2: z.paste(im.crop((900,700,1200,1000)).resize((600,600),Image.LANCZOS),(i*700+50,750))
z.save(S+'111439_frente_v3.jpg',quality=94)
a=np.array(Image.open(o).convert('L'),np.float32); b=np.array(Image.open(n).convert('L').resize((a.shape[1],a.shape[0])),np.float32)
(dx,dy),_=cv2.phaseCorrelate(a[500:1200,300:1700],b[500:1200,300:1700]); print('deslocamento do estofado',round(dx,2),round(dy,2),'dif media',round(float(np.abs(a-b)[600:1100,500:1500].mean()),2))
