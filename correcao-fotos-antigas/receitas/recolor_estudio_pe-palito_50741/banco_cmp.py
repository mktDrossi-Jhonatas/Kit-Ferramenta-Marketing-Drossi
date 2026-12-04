# compara as 14 fotos (tecido, miolo da mascara) com o banco Suede base PRETO; mostra amostra do banco x foto
import json,glob,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
d=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/50741 *')[0]+'/'
B=json.load(open(glob.glob('C:/Users/USER/Downloads/d Rossi*Studio_files/recolor-estofado/banco/banco_cores.json')[0],encoding='utf-8'))['tecidos']['Suede']['cores']
A=json.load(open('ajc.json',encoding='utf-8'));G=json.load(open('ajf.json',encoding='utf-8'))
base={'frente45':d+'_novas/Bege_frente45_2k_wG2GEA_banco_v1.jpg','costas45':d+'_novas/Bege_costas45_elisa32349_banco_v1.jpg'}
M={t:cv2.erode((np.array(Image.open(f'm_{t}_suave.png'))>250).astype(np.uint8),np.ones((15,15),np.uint8))>0 for t in base}
nome={'Azul Marinho':'Azul','Marrom Rato':'Marrom Rato'}
ft=ImageFont.truetype('arialbd.ttf',26);fs=ImageFont.truetype('arial.ttf',22)
cores=['Bege','Azul Marinho','Cinza','Grafite','Marrom','Marrom Rato','Preto']
S=Image.new('RGB',(1500,len(cores)*250+50),'white');dr=ImageDraw.Draw(S)
for x,t in [(10,'Cor'),(260,'Banco'),(500,'Foto (média do tecido)'),(800,'Assento'),(1050,'Costas')]:dr.text((x,10),t,fill='black',font=ft)
def rgb(lab):return tuple(int(round(v*255)) for v in cv2.cvtColor(np.float32([[lab]]),cv2.COLOR_LAB2RGB)[0,0])
for k,c in enumerate(cores):
    key=next(n for n in B if n.lower()==nome.get(c,c).lower());ref=np.array(B[key]['bases']['PRETO']['perfil']['lab'],float)
    y=50+k*250;med={}
    for t,p in (('frente45',base['frente45'] if c=='Bege' else G[c]),('costas45',base['costas45'] if c=='Bege' else A[c])):
        L=cv2.cvtColor(np.array(Image.open(p).convert('RGB')).astype(np.float32)/255,cv2.COLOR_RGB2LAB)[M[t]];med[t]=np.median(L,0)
        m=med[t];print(f"{c:13s} {t:8s} foto {m.round(1)} banco {ref} dE {np.linalg.norm(m-ref):.1f}  tom(a,b) {np.hypot(*(m[1:]-ref[1:])):.1f}  claridade {m[0]-ref[0]:+.1f}")
        im=Image.open(p).convert('RGB')
        crop=(520,860,900,1100) if t=='frente45' else (950,750,1330,990)
        S.paste(im.crop(crop).resize((240,200)),(800 if t=='frente45' else 1050,y+10))
    f=med['frente45'];dr.rectangle([260,y+10,490,y+210],fill=rgb(ref));dr.rectangle([500,y+10,730,y+210],fill=rgb(f))
    dr.text((10,y+60),c,fill='black',font=ft);dr.text((10,y+100),f"frente ΔE {np.linalg.norm(f-ref):.1f}",fill='black',font=fs)
    dr.text((10,y+130),f"tom costas {np.hypot(*(med['costas45'][1:]-ref[1:])):.1f}",fill='black',font=fs)
S.save('C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/m50741/50741_banco.jpg',quality=93)
