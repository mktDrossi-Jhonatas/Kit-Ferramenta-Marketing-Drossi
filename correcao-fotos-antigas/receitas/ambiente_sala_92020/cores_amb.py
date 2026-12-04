# ambiente 92034: so o sofa (mascara do 46929) sobre a sala aprovada. Whisky/Bege = IA; Preto/Verde/Camel = do Whisky; Branco = do Bege; Nozes = Whisky
import glob,numpy as np,cv2
from PIL import Image, ImageDraw, ImageFont, ImageOps
def d(p): return glob.glob('W:/2026/Corre*/_site/'+p)[0].replace(chr(92),'/')
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/k92020/'
A=d('Marisa/92020 *')
sala=np.array(Image.open(open('saida_Whisky2.txt',encoding='utf-8').read().strip()).convert('RGB'),np.float32)
ler=lambda c:np.array(Image.open(open(f'saida_{"Whisky2" if c=="Whisky" else c}.txt',encoding='utf-8').read().strip()).convert('RGB'),np.float32)
al=np.array(Image.open('masc_amb_suave.png').convert('L'),np.float32)/255
E=cv2.erode((al>0.99).astype(np.uint8),np.ones((9,9),np.uint8))>0
a2=cv2.GaussianBlur(cv2.dilate(al,np.ones((3,3))),(0,0),0.7)[...,None]
lab=lambda x:cv2.cvtColor((x/255).astype(np.float32),cv2.COLOR_RGB2LAB)
rgb=lambda l:np.clip(cv2.cvtColor(l.astype(np.float32),cv2.COLOR_LAB2RGB),0,1).astype(np.float32)*255
def borda(orig,novo):  # troca a cor ate a borda sem mexer no fundo
    nucleo=cv2.erode((al>0.9).astype(np.uint8),np.ones((5,5),np.uint8)).astype(np.float32)
    ext=lambda x:cv2.GaussianBlur(x*nucleo[...,None],(0,0),3.0)/np.maximum(cv2.GaussianBlur(nucleo,(0,0),3.0),1e-3)[...,None]
    f=(nucleo==0)[...,None]; return orig+al[...,None]*(np.where(f,ext(novo),novo)-np.where(f,ext(orig),orig))
from mancha import tirar
W=tirar(ler('Whisky')); B=tirar(ler('Bege')); LW=lab(W); LB=lab(B)
mw=np.median(LW[E],0); mb=np.median(LB[E],0); print('IA whisky',mw.round(1),'IA bege',mb.round(1))
def escura(L0,m,alvo,k,g):
    p70,p99=np.percentile(L0[E][:,0],[70,99.3]); h=np.clip((L0[...,0]-p70)/(p99-p70),0,1)**1.7; L=alvo[0]+(L0[...,0]-m[0])*k+g*h; L=np.where(L<6,6-5*np.tanh((6-L)/5),L)
    c=np.clip((L/alvo[0])**0.5,0.6,1.15)*np.where(L0[...,0]>m[0],1-0.35*np.clip((L0[...,0]-m[0])/30,0,1),1)
    return np.dstack([np.clip(L,0,100),alvo[1]*c,alvo[2]*c])
out={'Whisky':W}
out['Preto']=borda(W,rgb(escura(LW,mw,[15.0,-0.3,1.8],0.7,15)))
out['Verde']=borda(W,rgb(escura(LW,mw,[23.0,-4.6,9.0],0.8,11)))
dif=np.array([8.1,-3.1,3.4]); n=LW.copy(); w=np.clip(LW[...,0]/mw[0],0,1.15); c=np.clip(np.hypot(LW[...,1],LW[...,2])/np.hypot(mw[1],mw[2]),0,1.15)
n[...,0]+=dif[0]*w*0.9; n[...,1]+=dif[1]*c; n[...,2]+=dif[2]*c; out['Camel']=borda(W,rgb(n))
# Bege: tom da foto de estudio (+0,8 b quente), luz da IA
st=lab(np.array(Image.open(A+'/_novas/Bege_frente45_aberto_run5ONkQX_1_v1.png').convert('RGB'),np.float32))
ms=np.median(lab(np.array(Image.open(A+'/_novas/Bege_frente45_aberto_run5ONkQX_1_v1.png').convert('RGB'),np.float32)).reshape(-1,3)[(st.reshape(-1,3)[:,2]>5)&(st.reshape(-1,3)[:,0]>45)],0)
t=LB.copy(); cb=np.clip(np.hypot(LB[...,1],LB[...,2])/max(np.hypot(mb[1],mb[2]),1),0.5,1.3)
da=np.clip(ms[1]-mb[1],-6,6); db=np.clip(ms[2]+0.8-mb[2],-9,9); print('bege estudio',ms.round(1),'ajuste a,b',round(float(da),1),round(float(db),1))
t[...,1]+=da*cb+1.8*np.clip((mb[0]+5-LB[...,0])/30,0,1); t[...,2]+=db*cb; out['Bege']=borda(B,rgb(t))
Lt=lab(out['Bege']); br=Lt.copy(); br[...,0]=Lt[...,0]+(100-Lt[...,0])*0.04; br[...,1]=Lt[...,1]*0.15-0.35; br[...,2]=Lt[...,2]*0.2+0.5
out['Branco']=borda(out['Bege'],rgb(br)); out['Nozes']=W
for c,o in out.items():
    f=np.clip(sala*(1-a2)+o*a2+0.5,0,255).astype(np.uint8); Image.fromarray(f).save(f'prev_{c}.jpg',quality=95)
    print(c,np.median(lab(f.astype(np.float32))[E],0).round(1))
G=ImageFont.truetype('arial.ttf',30); z=Image.new('RGB',(2800,1520),'white'); D=ImageDraw.Draw(z)
q=Image.new('RGB',(2400,1200),'white'); Dq=ImageDraw.Draw(q)
for i,c in enumerate(['Bege','Branco','Preto','Verde','Whisky','Camel','Nozes']):
    x,y=(i%4)*700,(i//4)*760; z.paste(Image.open(f'prev_{c}.jpg').resize((690,690),Image.LANCZOS),(x+5,y+55)); D.text((x+14,y+12),c,font=G,fill='black')
    x,y=(i%3)*800,(i//3)*400; 
    if c!='Nozes': q.paste(Image.open(f'prev_{c}.jpg').crop((440,900,1640,1700)).resize((600,400),Image.LANCZOS),((i%3)*600,(i//3)*400))
z.save(S+'92020_ambientes.jpg',quality=93); q.crop((0,0,1800,800)).save(S+'92020_ambientes_zoom.jpg',quality=94)
