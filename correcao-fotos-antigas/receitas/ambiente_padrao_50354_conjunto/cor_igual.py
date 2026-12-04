import numpy as np,cv2,json,os,urllib.request
from PIL import Image,ImageDraw,ImageFont
j=json.load(urllib.request.urlopen('http://localhost:3700/api/produto/marisa-22'));P=j['dados']['pasta']
est={x['cor']:os.path.join(P,x['rel']) for x in j['estado']['final']['itens'] if x['tipo']=='frente45' and x.get('comp')=='sofa'}
rd=lambda p:np.array(Image.open(p).convert('RGB')).astype(np.float32)/255
lab=lambda x:cv2.cvtColor(x.astype(np.float32),cv2.COLOR_RGB2LAB)
cob=np.array(Image.open('masc_amb_suave.png').convert('L')).astype(np.float32)/255
reg=lambda l,B: np.concatenate([l[y0:y1,x0:x1].reshape(-1,3) for x0,y0,x1,y1 in B])
EB=[(330,565,480,615),(520,400,640,470)]; AB=[(550,1314,742,1346),(265,1166,477,1230),(1420,1362,1537,1389),(1675,1166,1823,1219)]
os.makedirs('ambF',exist_ok=True)
C=['Bege','Azul Marinho','Cinza','Grafite','Marrom','Marrom Rato','Preto']
for c in C:
    n=c.replace(' ','-'); fonte=(f'ambC_{n}.jpg' if c in('Bege','Cinza','Marrom Rato') else f'amb_{n}.jpg')
    e=reg(lab(rd(est[c])),EB); I=rd(fonte); L=lab(I); m=reg(L,AB); alvo=np.median(e,0); tem=np.median(m,0)
    d=alvo[1:]+np.array([0.0,0.8 if alvo[0]>40 else 0.0])-tem[1:]
    w=np.clip(L[...,0]/max(float(tem[0]),8),0.45,1.15)[...,None]
    O=L.copy(); O[...,1:]=L[...,1:]+d*w
    fin=I*(1-cob[...,None])+np.clip(cv2.cvtColor(O.astype(np.float32),cv2.COLOR_LAB2RGB),0,1)*cob[...,None]
    fin=np.where(cob[...,None]>0.002,fin,I)
    Image.fromarray(np.round(np.clip(fin,0,1)*255).astype(np.uint8)).save(f'ambF/{n}.jpg',quality=95,subsampling=0)
    print(f'{c:12s} estudio {alvo.round(1)} ambiente {np.median(reg(lab(fin),AB),0).round(1)}')
F=ImageFont.truetype('arialbd.ttf',26)
Z=Image.new('RGB',(7*330,2*330+70),'white'); d_=ImageDraw.Draw(Z)
T=Image.new('RGB',(4*610,2*650),'white'); dt=ImageDraw.Draw(T)
for i,c in enumerate(C):
    a=Image.open(f"ambF/{c.replace(' ','-')}.jpg")
    Z.paste(Image.open(est[c]).convert('RGB').crop((230,330,730,830)).resize((326,326),1),(i*330,30)); Z.paste(a.crop((90,1000,990,1900)).resize((326,326),1),(i*330,396)); d_.text((i*330+6,2),c,fill=(0,0,0),font=F)
    x,y=(i%4)*610,(i//4)*650; T.paste(a.resize((600,600),1),(x,y+40)); dt.text((x+8,y+4),c,fill=(0,0,0),font=F)
d_.text((6,366),'ambiente',fill=(200,0,0),font=F); Z.save('cmp.jpg',quality=95); T.save('cores.jpg',quality=95)
