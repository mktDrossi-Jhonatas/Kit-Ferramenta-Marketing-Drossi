# folha: cada cor da 90003 x amostra do banco x a mesma cor ja aprovada na Marisa 50990; mais zoom das emendas
import json,glob,numpy as np,cv2,urllib.request
from PIL import Image,ImageDraw,ImageFont
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/m90003/'
B=json.load(open('C:/Users/USER/Downloads/d Rossi · Studio_files/recolor-estofado/banco/banco_cores.json',encoding='utf-8'))['tecidos']['Suede']['cores']
d=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/90003 *')[0]+'/';F=json.load(open('fontes.json'))
r=json.load(urllib.request.urlopen('http://localhost:3700/api/produto/marisa-27'));rd=r['dados']['pasta'].replace(chr(92),'/')+'/'
old={(i['cor'],i['tipo']):rd+i['rel'] for i in r['estado']['final']['itens']}
G=json.load(open('ajf.json',encoding='utf-8'));A=json.load(open('ajc.json',encoding='utf-8'))
mf=cv2.erode((np.array(Image.open('m_frente45_suave.png'))>250).astype(np.uint8),np.ones((15,15),np.uint8))>0
mr=cv2.erode((np.array(Image.open('../recolor_estudio_giratoria-mm30_50990/m_frente45_suave.png'))>250).astype(np.uint8),np.ones((15,15),np.uint8))>0
def med(p,m): return np.median(cv2.cvtColor(np.array(Image.open(p).convert('RGB')).astype(np.float32)/255,cv2.COLOR_RGB2LAB)[m],0)
ft=ImageFont.truetype('arialbd.ttf',26);fs=ImageFont.truetype('arial.ttf',22)
cores=['Bege','Azul Marinho','Cinza','Grafite','Marrom','Marrom Rato','Preto']
W=Image.new('RGB',(1640,len(cores)*430+50),'white');dr=ImageDraw.Draw(W)
for x,t in [(10,'Cor'),(250,'Amostra do banco'),(560,'90003 nova'),(1000,'50990 aprovada')]: dr.text((x,12),t,fill='black',font=ft)
for k,c in enumerate(cores):
    y=50+k*430;key=next(n for n in B if n.lower()==c.lower()) if any(n.lower()==c.lower() for n in B) else 'Azul'
    ref=np.array(B[key]['bases']['PRETO']['perfil']['lab'],np.float32)
    sw=tuple(int(v) for v in np.round(cv2.cvtColor(ref[None,None,:],cv2.COLOR_LAB2RGB)[0,0]*255))
    p=d+F['frente45'] if c=='Bege' else G[c];q=old[(c,'frente45')]
    a,b=med(p,mf),med(q,mr)
    dr.rectangle((250,y+10,520,y+410),fill=sw)
    W.paste(Image.open(p).convert('RGB').resize((420,420),Image.LANCZOS),(560,y));W.paste(Image.open(q).convert('RGB').resize((420,420),Image.LANCZOS),(1000,y))
    dr.text((10,y+150),c,fill='black',font=ft)
    for x,n,v in [(10,'nova',a),(10,'50990',b)]:
        j=0 if n=='nova' else 1
        dr.text((x,y+195+j*30),f'{n}: dif. {float(np.hypot(*(v[1:]-ref[1:]))):.1f}',fill='black',font=fs)
    dr.text((1440,y+180),f'claridade\nbanco {ref[0]:.0f}\nnova {a[0]:.0f}\n50990 {b[0]:.0f}',fill='black',font=fs)
W.save(S+'90003_cores_comparar.jpg',quality=92)
Z=Image.new('RGB',(2410,1610),(255,0,0));k=0
for c in ['Preto','Marrom','Azul Marinho','Cinza']:
    Z.paste(Image.open(G[c]).crop((800,1220,1400,1520)).resize((1200,600),Image.LANCZOS),((k%2)*1210,(k//2)*610));k+=1
for i,c in enumerate(['Preto','Azul Marinho']): Z.paste(Image.open(A[c]).crop((860,150,1860,550)).resize((1000,400),Image.LANCZOS),(i*1210,1220))
Z.save(S+'zoom_cores.jpg',quality=93)
