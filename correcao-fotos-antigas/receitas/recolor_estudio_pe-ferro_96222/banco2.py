# Bege no tom do banco (Suede, base PRETO): frentes L81, costas L71; a,b do banco. Gera prévias (96222 costas; 96265 frente e costas)
import json,glob,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
g=lambda r:glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/%s *'%r)[0]+'/'
def ajusta(foto,masc,L_alvo,sai):
    cob=np.array(Image.open(masc)).astype(np.float32)/255
    nuc=cv2.erode((cob>0.99).astype(np.uint8),np.ones((5,5),np.uint8))
    rgb=np.array(Image.open(foto).convert('RGB'));enc=cv2.inpaint(rgb,(1-nuc).astype(np.uint8),5,cv2.INPAINT_TELEA).astype(np.float32)/255
    L=cv2.cvtColor(enc,cv2.COLOR_RGB2LAB);med=np.median(cv2.cvtColor(rgb.astype(np.float32)/255,cv2.COLOR_RGB2LAB)[nuc>0],0)
    alvo=np.array([L_alvo,0.35,10.2]);gm=np.log(alvo[0]/100)/np.log(med[0]/100);L[...,0]=100*np.clip(L[...,0]/100,0,1)**gm;w=np.clip(np.hypot(L[...,1],L[...,2])/np.hypot(*med[1:]),0,1.2)[...,None];L[...,1:]+=(alvo[1:]-med[1:])*w
    novo=np.clip(cv2.cvtColor(L,cv2.COLOR_LAB2RGB),0,1);fin=np.clip(rgb/255.0+cob[...,None]*(novo-enc),0,1)
    Image.fromarray(np.round(fin*255).astype(np.uint8)).save(sai,quality=95,subsampling=0)
    print(sai,med.round(1),'->',np.median(cv2.cvtColor(fin.astype(np.float32),cv2.COLOR_RGB2LAB)[nuc>0],0).round(1))
s='../m96265/';F=json.load(open(s+'fontes.json'))
ajusta(g(96222)+'_novas/Bege_costas45_2k_3pMntm_v1.png','m_costas45_suave.png',71,'Bege_costas45_banco.jpg')
ajusta(g(96265)+F['frente45'],s+'m_frente45_suave.png',81,s+'Bege_frente45_banco.jpg')
ajusta(g(96265)+F['costas45'],s+'m_costas45_suave.png',71,s+'Bege_costas45_banco.jpg')
ft=ImageFont.truetype('arialbd.ttf',30)
def folha(itens,cols,sai):
    f=Image.new('RGB',(cols*710-10,((len(itens)+cols-1)//cols)*740),(180,0,0));d=ImageDraw.Draw(f)
    for k,(t,p) in enumerate(itens):
        x,y=(k%cols)*710,(k//cols)*740;f.paste(Image.open(p).convert('RGB').resize((700,700),Image.LANCZOS),(x,y+38));d.text((x+8,y+4),t,fill='white',font=ft)
    f.save(sai,quality=94)
folha([('96222 frente (banco)','Bege_frente45_banco.jpg'),('96222 costas (banco)','Bege_costas45_banco.jpg')],2,'96222_bege.jpg')
folha([('96265 frente atual',g(96265)+F['frente45']),('96265 costas atual',g(96265)+F['costas45']),('96265 ambiente atual',g(96265)+'_novas/Bege_ambiente_sala_v1.jpg'),
('frente pelo banco',s+'Bege_frente45_banco.jpg'),('costas pelo banco',s+'Bege_costas45_banco.jpg'),('ambiente pelo banco',s+'ambF/Bege_ia_banco.jpg')],3,'96265_bege_cmp.jpg')
