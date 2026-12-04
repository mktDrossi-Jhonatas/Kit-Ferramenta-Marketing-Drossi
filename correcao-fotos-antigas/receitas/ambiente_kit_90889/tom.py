# tira o amarelo/verde das geracoes de Bege e Branco: so desloca a* e b* (luz, brilho e grao intactos)
import numpy as np,cv2,sys
from PIL import Image,ImageDraw,ImageFont
rd=lambda f:np.array(Image.open(f).convert('RGB'),np.float32)/255
cena=rd('ia/Whisky_ambiente_kit_limpo_v3.png'); m=np.array(Image.open('previas/masc.png').convert('L'),np.float32)/255
F=ImageFont.truetype('arialbd.ttf',40); W,H=1200,684
C=Image.new('RGB',(2*W+10,2*(H+60)),'white');D=ImageDraw.Draw(C)
#            a* alvo, b* alvo, variacao de cor mantida, ganho de L
for j,(c,ta,tb,k,dl) in enumerate([('Bege',3.2,15.0,.6,2.0),('Branco',0.0,4.2,.5,0.5)]):
    ant=np.array(Image.open(f'previas_v4/{c}.jpg').convert('RGB'))
    lab=cv2.cvtColor(rd(f'previas_v4/{c}.jpg'),cv2.COLOR_RGB2LAB); med=np.median(lab[m>.99],0); print(c,'antes Lab',med.round(1))
    n=lab.copy()
    n[...,0]=lab[...,0]+dl*np.clip((95-lab[...,0])/30,0,1)
    n[...,1]=ta+(lab[...,1]-med[1])*k; n[...,2]=tb+(lab[...,2]-med[2])*k
    o=np.clip(cv2.cvtColor(n,cv2.COLOR_LAB2RGB),0,1)
    o=np.uint8(np.clip((cena*(1-m[...,None])+o*m[...,None])*255+.5,0,255))
    Image.fromarray(o).save(f'previas_v5/{c}.jpg',quality=95,subsampling=0)
    y=j*(H+60)
    for i,(t,a) in enumerate([('antes',ant),('depois',o)]):
        x=i*(W+10); D.text((x+12,y+8),f'{c}: {t}',fill='black',font=F)
        C.paste(Image.fromarray(a).crop((220,880,1920,1850)).resize((W,H),Image.LANCZOS),(x,y+60))
C.save(sys.argv[1],quality=93)
