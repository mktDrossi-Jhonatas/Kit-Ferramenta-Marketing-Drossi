# 6 cores: estofado aprovado da 92020 sobre a base X da Bege aprovada da 91467. Local, sem credito.
import glob,numpy as np,cv2
from PIL import Image,ImageDraw
D=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/92020 *')[0]+'/'
ler=lambda p:np.array(Image.open(p).convert('RGB').resize((2048,2048),Image.LANCZOS),np.float32)
el=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
def masc(rel):
    f=glob.glob('../../data/mascaras/marisa-14__'+rel.replace('/','_')+'.png')
    return np.array(Image.open(f[0]).convert('L').resize((2048,2048)),np.float32)/255 if f else None
F={'Branco':'_novas/Branco_{t}_recolor_rcmx3n_v1.jpg','Preto':'_novas/Preto_{t}_recolor_rcmx3n_v1.jpg','Verde':'_novas/Verde_{t}_recolor_rcmx3n_v1.jpg',
 'Whisky':{'frente45':'_novas/Whisky_frente45_aberto_runs3GSCY_1_v1.png','costas45':'_novas/Whisky_costas45_igualada_v1.png'},
 'Camel':'_novas/Camel_{t}_whisky_v2.jpg','Nozes':'_novas/Nozes_{t}_whisky_v1.png'}
for t in ('frente45','costas45'):
    base=ler(f'previas/Bege_{t}.png'); mb=np.array(Image.open(f'previas/m92020_{t}.png').convert('L'),np.float32)/255
    lab=cv2.cvtColor(base/255,cv2.COLOR_RGB2LAB)
    tubo=(lab[...,0]<80)&(lab[...,2]>20)&(mb<.5)
    for c,f in F.items():
        rel=f[t] if isinstance(f,dict) else f.format(t=t)
        cor=ler(D+rel)
        m=masc(rel); origem='propria'
        if m is None:
            origem='bege' if c in('Branco','Preto','Verde') else 'whisky'
            m=mb if origem=='bege' else masc(F['Whisky'][t])
        # apaga o estofado bege de baixo: tudo no anel que nao e tubo vira fundo
        zona=(cv2.dilate((np.maximum(mb,m)>.02).astype(np.uint8),el(11))>0)
        tubo_d=cv2.dilate(tubo.astype(np.uint8),el(3))>0
        suja=zona&~tubo_d
        p=(~zona&~cv2.dilate(tubo.astype(np.uint8),el(15)).astype(bool)).astype(np.float32)
        fundo=np.where(suja[...,None],cv2.GaussianBlur(base*p[...,None],(0,0),12)/np.maximum(cv2.GaussianBlur(p,(0,0),12),1e-5)[...,None],base)
        # prolonga as pernas ate o tecido
        perto=np.zeros_like(m,bool)
        for k in range(1,19): perto|=np.roll(m,k,0)>.5
        achou=np.zeros_like(m,bool)
        for k in range(1,19):
            g=(~achou)&perto&(m<.98)&(~tubo)&np.roll(tubo,-k,0)
            fundo=np.where(g[...,None],np.roll(base,-(k+2),0),fundo);achou|=g
        if c=='Branco':  # filete escuro da base antiga na borda de baixo do estofado
            L=cv2.cvtColor(cor/255,cv2.COLOR_RGB2LAB)[...,0]
            borda=(m>0)&(cv2.erode((m>.5).astype(np.uint8),np.ones((17,17)))==0)&(np.roll(m,-14,0)<.3)
            m=cv2.GaussianBlur(np.where(borda&(L<62),0,m).astype(np.float32),(0,0),.7)
        o=fundo*(1-m[...,None])+cor*m[...,None]
        Image.fromarray(np.uint8(o.clip(0,255)+.5)).save(f'previas/{c}_{t}.jpg',quality=95)
        print(c,t,'mascara',origem,'px diferentes',int((np.abs(m-mb)>.5).sum()))
    Image.open(f'previas/Bege_{t}.png').save(f'previas/Bege_{t}.jpg',quality=95)
CS=['Bege','Whisky','Camel','Nozes','Branco','Preto','Verde']
B={'frente45':[(250,1150,550,1400),(1150,1330,1450,1580),(1500,1100,1800,1350)],'costas45':[(150,1000,450,1250),(1300,1230,1600,1480),(1700,980,2000,1230)]}
for t in B:
    im=Image.new('RGB',(2800,1440),'white');d=ImageDraw.Draw(im)
    z=Image.new('RGB',(1800,7*250),'white');dz=ImageDraw.Draw(z)
    for k,c in enumerate(CS):
        a=Image.open(f'previas/{c}_{t}.jpg')
        im.paste(a.resize((700,700),Image.LANCZOS),(k%4*700,k//4*720+20));d.text((k%4*700+8,k//4*720+6),c,fill='black')
        for j,b in enumerate(B[t]): z.paste(a.crop(b).resize((600,500),Image.LANCZOS).resize((600,500)).crop((0,0,600,500)).resize((300,250)),(j*600,k*250)); z.paste(a.crop((b[0]+60,b[1]+40,b[0]+210,b[1]+165)).resize((300,250),Image.NEAREST),(j*600+300,k*250))
    im.save(f'previas/grade_{t}.jpg',quality=92); z.save(f'previas/zoom_{t}.jpg',quality=92)
