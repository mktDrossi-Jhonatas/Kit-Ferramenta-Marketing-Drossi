import json,glob,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
b=json.load(open('C:/Users/USER/Downloads/d Rossi · Studio_files/recolor-estofado/banco/banco_cores.json',encoding='utf-8'))['tecidos']['Suede']['cores']
nomes={'Bege':'Bege','Azul Marinho':'Azul','Cinza':'Cinza','Grafite':'Grafite','Marrom':'Marrom','Marrom Rato':'Marrom rato','Preto':'Preto'}
lab=lambda p:cv2.cvtColor(np.array(Image.open(p).convert('RGB')).astype(np.float32)/255,cv2.COLOR_RGB2LAB)
sw=lambda l:tuple(int(v) for v in (cv2.cvtColor(np.array([[l]],np.float32),cv2.COLOR_LAB2RGB)[0,0]*255).clip(0,255))
m=cv2.erode((np.array(Image.open('masc_amb_suave.png'))>250).astype(np.uint8),np.ones((9,9),np.uint8))>0
ft=ImageFont.truetype('arialbd.ttf',24);fp=ImageFont.truetype('arial.ttf',20)
F=Image.new('RGB',(7*360,40+400+3*150),(55,55,55));d=ImageDraw.Draw(F)
for k,(c,n) in enumerate(nomes.items()):
    ref=np.array(b[n]['bases']['PRETO']['perfil']['lab'],float);L=lab(f"ambF/{c.replace(' ','-')}.jpg")
    seat=np.median(L[1195:1240,1020:1360].reshape(-1,3),0);todo=np.median(L[m],0)
    # área iluminada com a mesma claridade do banco: separa o desvio de tom do efeito da luz
    x=L[m];perto=x[np.abs(x[:,0]-ref[0])<4];ig=np.median(perto,0) if len(perto)>800 else None
    x0=k*360;d.text((x0+8,8),c,fill='white',font=ft)
    F.paste(Image.open(f"ambF/{c.replace(' ','-')}.jpg").convert('RGB').crop((420,700,1580,1860)).resize((350,350),Image.LANCZOS),(x0,44))
    for j,(t,v) in enumerate([('banco',ref),('assento (luz)',seat),('mesma claridade',ig)]):
        y=440+j*150
        if v is None: d.text((x0+10,y+50),'sem área com essa claridade',fill='white',font=fp);continue
        d.rectangle((x0+5,y,x0+345,y+140),fill=sw(v));cor='black' if v[0]>55 else 'white';d.text((x0+14,y+8),t,fill=cor,font=fp)
    tom=lambda v:float(np.hypot(*(v[1:]-ref[1:])))
    print(f"{c:12s} banco {ref.round(1)} | assento {seat.round(1)} tom {tom(seat):.1f} | mesma L {None if ig is None else ig.round(1)} tom {'-' if ig is None else round(tom(ig),1)} n={len(perto)} | mediana {todo.round(1)}")
F.save('50990_amb_banco.jpg',quality=94)
