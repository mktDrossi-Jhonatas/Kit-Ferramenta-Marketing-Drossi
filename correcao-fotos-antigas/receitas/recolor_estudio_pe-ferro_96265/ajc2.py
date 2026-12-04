# ajuste de luminosidade só no tecido das costas claras (prévia): Bege sobe para L 72, Cinza e Marrom Rato descem para L 55
import json,glob,os,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
d=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/96265 *')[0]+'/'
F=json.load(open('fontes.json'));R=json.load(open('rec.json',encoding='utf-8'))
cob=np.array(Image.open('m_costas45_suave.png')).astype(np.float32)/255
nuc=cv2.erode((cob>0.99).astype(np.uint8),np.ones((5,5),np.uint8))
fx=cv2.dilate((cob>0.002).astype(np.uint8),np.ones((9,9),np.uint8))
fora=((fx>0)&(nuc==0)).astype(np.uint8)|((cv2.dilate(fx,np.ones((13,13),np.uint8))>0)&(fx==0)).astype(np.uint8)
os.makedirs('ajc',exist_ok=True);ft=ImageFont.truetype('arialbd.ttf',28)
cores=['Bege','Azul Marinho','Cinza','Grafite','Marrom','Marrom Rato','Preto']
K=64.6/76.2   # mesma proporção costas/frente do Bege aprovado
mf=cv2.erode((np.array(Image.open('m_frente45_suave.png'))>250).astype(np.uint8),np.ones((15,15),np.uint8))>0
folha=Image.new('RGB',(4*1410-10,2*740),(180,0,0));dr=ImageDraw.Draw(folha);saidas={}
for k,c in enumerate(cores):
    fr=d+(F['frente45'] if c=='Bege' else R[c+'|frente45']);p=d+(F['costas45'] if c=='Bege' else R[c+'|costas45']);q=p
    if c!='Bege':
        rgb=np.array(Image.open(p).convert('RGB'))
        med=np.median(cv2.cvtColor(rgb.astype(np.float32)/255,cv2.COLOR_RGB2LAB)[nuc>0][:,0])
        alvo=K*np.median(cv2.cvtColor(np.array(Image.open(fr).convert('RGB')).astype(np.float32)/255,cv2.COLOR_RGB2LAB)[mf][:,0])
        enc=cv2.inpaint(rgb,(1-nuc).astype(np.uint8),5,cv2.INPAINT_TELEA).astype(np.float32)/255
        L=cv2.cvtColor(enc,cv2.COLOR_RGB2LAB)
        g=np.log(alvo/100)/np.log(med/100);L[...,0]=100*np.clip(L[...,0]/100,0,1)**g
        novo=np.clip(cv2.cvtColor(L,cv2.COLOR_LAB2RGB),0,1)
        fin=np.clip(rgb/255.0+cob[...,None]*(novo-enc),0,1)
        q=f'ajc/{c.replace(" ","-")}_costas45.jpg';Image.fromarray(np.round(fin*255).astype(np.uint8)).save(q,quality=95,subsampling=0);saidas[c]=q
        print(c,round(float(med),1),'->',round(float(alvo),1))
    x,y=(k%4)*1410,(k//4)*740
    folha.paste(Image.open(fr).convert('RGB').resize((700,700),Image.LANCZOS),(x,y+38));folha.paste(Image.open(q).convert('RGB').resize((700,700),Image.LANCZOS),(x+700,y+38))
    dr.text((x+8,y+4),c,fill='white',font=ft)
folha.save('96265_pares.jpg',quality=94);json.dump(saidas,open('ajc.json','w',encoding='utf-8'),ensure_ascii=False)
