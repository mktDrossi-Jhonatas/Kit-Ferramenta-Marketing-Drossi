# devolve o brilho do Corano nas cores escuras: so muda a luz (L) em Lab a partir do Bege; tom no valor do banco; fundo intacto
import glob,json,numpy as np,cv2
from PIL import Image
def d(p): return glob.glob('W:/2026/Corre*/_site/'+p)[0].replace(chr(92),'/')
A=d('Marisa/92034 *')+'/'; F=json.load(open('fontes.json'))
B=json.load(open('C:/Users/USER/Downloads/d Rossi · Studio_files/recolor-estofado/banco/banco_cores.json',encoding='utf-8'))['tecidos']['Corano']['cores']
B={c:np.array(v['bases']['PRETO']['perfil']['lab']) for c,v in B.items()}
def lab(p): return cv2.cvtColor(np.array(Image.open(p).convert('RGB'),np.float32)/255,cv2.COLOR_RGB2LAB)
# Camel nao esta no banco: banco do Whisky + diferenca Camel-Whisky medida nas fotos do site
def site(c):
    l=lab(A+c+'/foto_02.jpg').reshape(-1,3); return np.median(l[(np.hypot(l[:,1],l[:,2])>18)&(l[:,0]>25)],0)
B['Camel']=B['Whisky']+(site('Camel')-site('Whisky')); print('Camel alvo',np.round(B['Camel'],1))
#        contraste, brilho, grao
P={'Preto':(0.95,24,1.5),'Verde':(0.95,20,1.4),'Whisky':(1.05,16,1.35),'Camel':(1.05,13,1.3)}
R={}
for t,f in F.items():
    src=lab(A+f); a=np.array(Image.open(f'm_{t}_suave.png').convert('L'),np.float32)/255
    m=cv2.erode((a>0.8).astype(np.uint8),np.ones((5,5)))>0
    Ls=src[...,0]; w=(a>0.5).astype(np.float32); fill=Ls.copy(); fill[a<=0.5]=np.median(Ls[m])
    fino=cv2.GaussianBlur(fill,(0,0),2.2); alta=np.where(cv2.erode(m.astype(np.uint8),np.ones((9,9)))>0,fill-fino,0)
    suave=cv2.GaussianBlur(fill*w,(0,0),1.2)/np.maximum(cv2.GaussianBlur(w,(0,0),1.2),1e-3)
    med=np.median(suave[m]); lo,p70,p99=np.percentile(suave[m],[2,68,99.4])
    h=np.clip((suave-p70)/(p99-p70),0,1)**1.7
    for c,(g,k,gr) in P.items():
        T=B[c]; esc=T[0]/med
        # sombra proporcional a luminancia (multiplicativa), reflexo somado nas partes que ja pegam luz
        L=T[0]*np.clip(suave/med,0,2)**(g/esc**0 *2.0 if False else 1.0)
        L=T[0]+(suave-med)*g*np.where(suave<med,min(1.0,esc*1.6),0.75)+k*h+alta*gr*np.clip(0.55+h,0,1.2)
        L=np.clip(L,3,97)
        kc=np.clip(0.45+0.55*L/T[0],0.5,1.12)*(1-0.35*h)
        novo=np.stack([L,T[1]*kc,T[2]*kc],-1).astype(np.float32)
        L2=novo[...,0]; novo[...,0]+= T[0]-np.median(L2[m])
        rgbn=np.clip(cv2.cvtColor(novo,cv2.COLOR_LAB2RGB),0,1)*255
        orig=np.array(Image.open(A+f).convert('RGB'),np.float32)
        base=np.array(Image.open(f'm_{t}_suave.png').convert('L'),np.float32)[...,None]/255
        # borda: foto + alfa*(tecido novo - tecido velho), com o tecido velho estendido para fora
        ext=lambda x:cv2.GaussianBlur(x*m[...,None],(0,0),2.0)/np.maximum(cv2.GaussianBlur(m.astype(np.float32),(0,0),2.0),1e-3)[...,None]
        faixa=(~m)[...,None]
        vel=np.where(faixa,ext(orig),orig); nov=np.where(faixa,ext(rgbn.astype(np.float32)),rgbn)
        out=np.clip(orig+base*(nov-vel)+0.5,0,255).astype(np.uint8)
        n=f'{c}_{t}_brilho.jpg'; Image.fromarray(out).save('prev_'+n,quality=95); R[c+'|'+t]=n
        print(c,t,np.round(np.median(lab('prev_'+n)[m],0),1),np.round(T,1))
json.dump(R,open('brilho.json','w'),indent=1)
