# pes dourados: recorte dos pes tirado do Bege (saida do trocar_cor_base_2x) aplicado a todas as cores, com brilho metalico
import glob,sys,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
D=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/96094 *')[0]+'/_novas/'
rd=lambda p,s=None:np.array(Image.open(p).convert('RGB') if s is None else Image.open(p).convert('RGB').resize(s,Image.LANCZOS),np.float32)
lab=lambda x:cv2.cvtColor(np.float32(x/255),cv2.COLOR_RGB2LAB)
CS=['Bege','Whisky','Camel','Nozes','Branco','Preto','Verde']
F=ImageFont.truetype('arialbd.ttf',34)
z=Image.new('RGB',(2800,1700),'white');d=ImageDraw.Draw(z)
for r,t in enumerate(('frente45','costas45')):
    g=Image.open(f'previas/Bege_{t}.jpg');S=g.size
    G=rd(f'previas/Bege_{t}.jpg');O=rd(D+f'Bege_{t}_pe-ferro_v1.jpg',S)
    LO=lab(O);LG=lab(G)
    m=np.uint8(((LG[...,2]-LO[...,2])>14))
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3)));m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5)))
    m=m&np.uint8(LO[...,0]<62)          # so onde era metal preto
    n,cc,st,_=cv2.connectedComponentsWithStats(m)
    m=np.uint8(np.isin(cc,[i for i in range(1,n) if st[i,4]>400]))
    k=S[0]/2048
    al=cv2.GaussianBlur(cv2.dilate(m,np.ones((3,3))).astype(np.float32),(0,0),.8*k)
    med=np.median(LO[...,0][m>0])
    for j,c in enumerate(CS):
        A=rd(D+f'{c}_{t}_pe-ferro_v1.jpg',S);L=lab(A)[...,0]
        Ln=56+1.9*(L-med);Ln=np.where(Ln>74,74+20*np.tanh((Ln-74)/20),Ln);Ln=np.where(Ln<30,30-8*np.tanh((30-Ln)/8),Ln)
        w=np.clip((Ln-70)/22,0,1)
        ouro=np.clip(cv2.cvtColor(np.float32(np.dstack([Ln,4-3*w,40-16*w])),cv2.COLOR_LAB2RGB),0,1)*255
        o=np.uint8(np.clip(A*(1-al[...,None])+ouro*al[...,None]+.5,0,255))
        im=Image.fromarray(o);im.save(f'final_previas/{c}_{t}.jpg',quality=95,subsampling=0)
        x,y=j%4*700,(r*2+j//4)*425
        z.paste(im.resize((700,700),Image.LANCZOS).crop((60,130,640,640)).resize((435,383),Image.LANCZOS),(x+130,y+42))
        d.text((x+130,y+4),c+(' (frente)' if r==0 else ' (costas)'),font=F,fill='black')
    Image.fromarray(np.uint8(al*255)).save(f'final_previas/masc_{t}.png')
S_=sys.argv[1];z.save(S_+'/96036_pes.jpg',quality=93)
q=Image.new('RGB',(2000,1000),'white')
for k_,(c,t) in enumerate((('Preto','frente45'),('Branco','costas45'))):
    q.paste(Image.open(f'final_previas/{c}_{t}.jpg').resize((2048,2048),Image.LANCZOS).crop((300,900,1500,2100)).resize((1000,1000),Image.LANCZOS),(k_*1000,0))
q.save(S_+'/zoom.jpg',quality=93)
