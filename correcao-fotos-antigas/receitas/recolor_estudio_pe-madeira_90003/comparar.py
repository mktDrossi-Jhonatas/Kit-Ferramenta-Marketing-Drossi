# folha de comparacao: foto nova x aprovados x site x banco (Bege Suede e madeira)
import glob,json,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/m90003/'
def P(ref,rel): return glob.glob(f'W:/2026/Dmov/Corre*Fotos/*/{ref} *')[0]+'/'+rel
B=json.load(open('C:/Users/USER/Downloads/d Rossi · Studio_files/recolor-estofado/banco/banco_cores.json',encoding='utf-8'))
alvo=np.array(B['tecidos']['Suede']['cores']['Bege']['bases']['PRETO']['perfil']['lab'],np.float32)
L=[('90003 NOVA (ajustada ao banco)',S+'Bege_frente45_banco.jpg'),('90003 foto atual do site',P(90003,'Bege/foto_01.jpg')),
 ('Marisa 50741 aprovada',P(50741,'_novas/Bege_frente45_2k_wG2GEA_banco_v1.jpg')),('Marisa 50990 aprovada',P(50990,'_novas/Bege_frente45_2k_7zATcs_banco_v1.jpg')),
 ('Elisa 92686 aprovada (mesma base)',P(92686,'_enviadas/92686__novas_Bege_frente45_base_runTvyDPn_1_v1_2.jpg')),('Marisa 90049 aprovada (madeira castanho)',P(90049,'_novas/Bege_frente45_aberto_run147Zsf_1_semcostura_v2.png'))]
E=np.ones((9,9),np.uint8)
def med(p):
    a=np.array(Image.open(p).convert('RGB').resize((1024,1024),Image.LANCZOS)).astype(np.float32)/255;l=cv2.cvtColor(a,cv2.COLOR_RGB2LAB)
    out=[]
    for m in [(l[...,0]>45)&(l[...,0]<93)&(l[...,2]>4)&(l[...,2]<18)&(l[...,1]<8),(l[...,0]>20)&(l[...,0]<75)&(l[...,2]>22)]:
        m=cv2.erode(m.astype(np.uint8),E);n,lab,st,_=cv2.connectedComponentsWithStats(m)
        m=np.isin(lab,[i for i in range(1,n) if st[i,4]>600])
        out.append((np.median(l[m],0),m))
    return out
def rgb(lab): return tuple(int(v) for v in np.round(cv2.cvtColor(np.array([[lab]],np.float32),cv2.COLOR_LAB2RGB)[0,0]*255))
f=ImageFont.truetype('arial.ttf',24);fb=ImageFont.truetype('arialbd.ttf',28)
W=640;H=W+190;c=Image.new('RGB',(W*3,H*2+60),'white');d=ImageDraw.Draw(c)
d.text((16,14),f'Banco de cores, Bege Suede: claridade {alvo[0]:.0f}, tom a {alvo[1]:.1f} / b {alvo[2]:.1f}',fill='black',font=fb);d.rectangle((W*3-420,6,W*3-16,54),fill=rgb(alvo))
for i,(t,p) in enumerate(L):
    x,y=(i%3)*W,60+(i//3)*H;c.paste(Image.open(p).convert('RGB').resize((W,W),Image.LANCZOS),(x,y+34));d.text((x+10,y+6),t,fill='black',font=fb)
    (tec,m1),(mad,m2)=med(p);q=y+W+40
    dt=float(np.hypot(*(tec[1:]-alvo[1:])));
    for j,(n,v) in enumerate([('Tecido',tec),('Madeira',mad)]):
        d.rectangle((x+10,q+j*66,x+150,q+j*66+58),fill=rgb(v),outline=(150,150,150))
        d.text((x+165,q+j*66+3),f'{n}: claridade {v[0]:.0f}',fill='black',font=f);d.text((x+165,q+j*66+30),f'tom a {v[1]:.1f} / b {v[2]:.1f}'+(f'  (dif. banco {dt:.1f})' if j==0 else ''),fill='black',font=f)
    print(t,tec.round(1),round(dt,1),mad.round(1))
    for k,m in enumerate((m1,m2)):
        Image.fromarray((m*255).astype(np.uint8)).resize((300,300)).save(S+f'dbg_{i}_{k}.png')
c.save(S+'90003_comparar_banco.jpg',quality=93)
