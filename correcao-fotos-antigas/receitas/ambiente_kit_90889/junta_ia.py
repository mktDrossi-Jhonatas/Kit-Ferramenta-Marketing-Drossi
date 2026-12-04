# Bege e Branco = cena aprovada + so as poltronas das novas geracoes por IA (sem ajuste de cor)
import numpy as np,sys
from PIL import Image,ImageDraw,ImageFont
rd=lambda f:np.array(Image.open(f).convert('RGB'),np.float32)
cena=rd('ia/Whisky_ambiente_kit_limpo_v3.png'); m=np.array(Image.open('previas/masc.png').convert('L'),np.float32)[...,None]/255
S='../base-alta_poltrona_90889/previas/'
F=ImageFont.truetype('arialbd.ttf',40)
C=Image.new('RGB',(2400,2*(760+60)),'white');D=ImageDraw.Draw(C)
for i,(c,f) in enumerate([('Bege','ia/Bege_ambiente_kit_2k_ugRCgb_v1.png'),('Branco','ia/Branco_ambiente_kit_2k_tky8xV_v1.png')]):
    ia=rd(f); out=np.uint8(np.clip(cena*(1-m)+ia*m+.5,0,255)); Image.fromarray(out).save(f'previas_v4/{c}.jpg',quality=95,subsampling=0)
    x=out[m[...,0]>.99]; print(c,np.median(x,0),np.percentile(x,[5,99],axis=0).tolist(),'estourado %',round(float((x.min(1)>250).mean()*100),2))
    y=i*820; D.text((15,y+8),c+' no ambiente (IA)',fill='black',font=F); D.text((1660,y+8),'Estúdio (aprovado)',fill='black',font=F)
    C.paste(Image.fromarray(out).crop((130,780,1950,2040)).resize((1098,760),Image.LANCZOS) if False else Image.fromarray(out).crop((200,860,1930,1900)).resize((1630,980),Image.LANCZOS).resize((1264,760),Image.LANCZOS),(150,y+60))
    C.paste(Image.open(S+f'{c}_frente45.jpg').convert('RGB').resize((760,760),Image.LANCZOS),(1640,y+60))
C.save(sys.argv[1],quality=93)
o=Image.new('RGB',(2400,2000),'white')
for i,f in enumerate(['Bege','Branco']):
    o.paste(rd and Image.open([ 'ia/Bege_ambiente_kit_2k_ugRCgb_v1.png','ia/Branco_ambiente_kit_2k_tky8xV_v1.png'][i]).convert('RGB').resize((1200,1200)),(i*1200,0))
    o.paste(Image.open(f'previas_v4/{f}.jpg').crop((600,1100,1400,1750)).resize((1200,975)),(i*1200,1200))
o.crop((0,0,2400,2000)).save(sys.argv[2],quality=90)
