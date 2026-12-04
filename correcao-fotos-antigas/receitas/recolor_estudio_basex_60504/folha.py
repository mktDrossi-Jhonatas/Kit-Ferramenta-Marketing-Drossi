import json,glob,numpy as np,cv2
from PIL import Image,ImageDraw
base='W:/2026/Dmov/Corre*Fotos/Marisa/'
d=glob.glob(base+'60464 *')[0]+'/'; r=glob.glob(base+'37010 *')[0]+'/'
F=json.load(open('fontes.json'));R=json.load(open('rec.json'))
est=json.load(open('../../data/estado.json',encoding='utf-8'))['marisa-18']
cores=['Bege','Azul Marinho','Cinza','Grafite','Marrom','Marrom Rato','Preto']
ref={}
raiz=json.load(open('../../data/estado.json',encoding='utf-8'))['marisa-4']['final']['itens']
for i in raiz: ref[(i['cor'],i['tipo'])]=r+i['rel']
S=420
for t in ('frente45','costas45'):
    im=Image.new('RGB',(7*S,2*S+40),'white');dr=ImageDraw.Draw(im)
    mn=np.array(Image.open(f'm_{t}_suave.png'))>250; mr=None
    for k,c in enumerate(cores):
        p=d+(F[t] if c=='Bege' else R[c+'|'+t]); a=Image.open(p).convert('RGB')
        im.paste(a.resize((S,S),Image.LANCZOS),(k*S,20));dr.text((k*S+6,4),c+' - 60464 nova',fill='black')
        L=cv2.cvtColor(np.float32(a.resize((1024,1024)))/255,cv2.COLOR_RGB2LAB)
        m=cv2.resize(mn.astype(np.uint8),(1024,1024),interpolation=cv2.INTER_NEAREST)>0
        v=np.median(L[m],0); w=''
        if (c,t) in ref:
            b=Image.open(ref[(c,t)]).convert('RGB');im.paste(b.resize((S,S),Image.LANCZOS),(k*S,S+40));dr.text((k*S+6,S+24),c+' - 37010 aprovada',fill='black')
            B=cv2.cvtColor(np.float32(b.resize((1024,1024)))/255,cv2.COLOR_RGB2LAB)
            # tom: pixels do miolo
            w=np.median(B[250:600,380:680].reshape(-1,3),0)
        v2=np.median(L[250:600,380:680].reshape(-1,3),0)
        print(t,c,'nova',np.round(v2,1),'37010',np.round(w,1) if len(w) else '-')
    im.save(f'C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/e59702d1-136f-4096-baae-953b2a32fd85/scratchpad/60464_cores_{t}.jpg',quality=93)
    z=Image.new('RGB',(1600,800),'white')
    for k,c in enumerate(['Preto','Azul Marinho']):
        a=Image.open(d+R[c+'|'+t]).convert('RGB').resize((2048,2048))
        for j,bx in enumerate([(180,350,580,750),(1380,380,1780,780),(250,1050,650,1450) ,(1200,1050,1600,1450)]):
            z.paste(a.crop(bx),(j*400,k*400))
    z.save(f'C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/e59702d1-136f-4096-baae-953b2a32fd85/scratchpad/60464_bordas_{t}.jpg',quality=94)
