# ambiente 96036: ambientes aprovados da 96094 com os pes em dourado. Local, sem credito.
import glob,sys,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
D=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/96094 *')[0]+'/_novas/'
CS=['Bege','Whisky','Camel','Nozes','Branco','Preto','Verde']
k=2048/1932
cor=np.zeros((2048,2048),np.uint8)
for pts,w in (([(798,1415),(779,1583)],19),([(962,1440),(956,1512)],26),([(1265,1368),(1263,1440),(1272,1668)],32),([(1397,1322),(1398,1400),(1411,1580)],30),([(1235,1462),(1268,1450)],18),([(1372,1405),(1400,1395)],18)):
    cv2.polylines(cor,[np.int32(np.array(pts)*k)],False,1,int(w*k),cv2.LINE_8)
z=Image.new('RGB',(3200,1660),'white');d=ImageDraw.Draw(z);F=ImageFont.truetype('arialbd.ttf',30)
q=Image.new('RGB',(2800,2*760),'white')
for j,c in enumerate(CS):
    A=np.array(Image.open(D+f'{c}_ambiente_pe-ferro_v1.jpg').convert('RGB'),np.float32)
    lab=cv2.cvtColor(np.float32(A/255),cv2.COLOR_RGB2LAB);L=lab[...,0]
    if j==0 or True:
        # pes: escuros e neutros dentro do corredor; mesma mascara em todas as cores (tirada do Bege, o mais claro)
        if j==0:
            m=np.uint8((L<46)&(np.abs(lab[...,1])<9)&(lab[...,2]<17)&(cor>0))
            m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3)));m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5)))
            # montantes e pernas da direita: tracos lisos com a geometria da foto
            p4=np.zeros((8192,8192),np.uint8)
            for pts,w_ in (([(1341,1458),(1334,1550),(1348,1757)],17),([(1481,1408),(1479,1480),(1490,1585)],16)):
                cv2.polylines(p4,[np.int32(pts)*4],False,255,w_*4,cv2.LINE_AA)
            pm=cv2.resize(p4,(2048,2048),interpolation=cv2.INTER_AREA).astype(np.float32)/255
            al=np.maximum(cv2.GaussianBlur(cv2.dilate(m,np.ones((3,3))).astype(np.float32),(0,0),.8),pm)
            al[1681:1720,790:870]=0   # sombra do tapete sob o pe esquerdo
            med=np.median(L[m>0])
    Ln=42+1.7*(L-med);Ln=np.where(Ln>66,66+20*np.tanh((Ln-66)/20),Ln);Ln=np.where(Ln<20,20-8*np.tanh((20-Ln)/8),Ln)
    w=np.clip((Ln-62)/22,0,1)
    ouro=np.clip(cv2.cvtColor(np.float32(np.dstack([Ln,5-2*w,36-12*w])),cv2.COLOR_LAB2RGB),0,1)*255
    o=np.uint8(np.clip(A*(1-al[...,None])+ouro*al[...,None]+.5,0,255))
    im=Image.fromarray(o);im.save(f'previas/{c}_ambiente_pe-dourado_v1.jpg',quality=95,subsampling=0)
    z.paste(im.resize((790,790),Image.LANCZOS),(j%4*800+5,j//4*830+38));d.text((j%4*800+10,j//4*830+3),c,fill='black',font=F)
    q.paste(im.crop((740,1040,1540,1780)).resize((700,648),Image.LANCZOS),(j%4*700,j//4*760))
Image.fromarray(np.uint8(al*255)).save('previas/masc.png')
z.save(sys.argv[1]+'/96036_ambiente.jpg',quality=93);q.save(sys.argv[1]+'/zoom.jpg',quality=93)
