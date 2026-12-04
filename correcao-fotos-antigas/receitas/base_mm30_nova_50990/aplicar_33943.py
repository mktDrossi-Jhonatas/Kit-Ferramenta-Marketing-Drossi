# 33943 ambiente: conjunto descido 25 px (escolhido) nas 7 cores; fundo preenchido calculado no Bege. arquivos NOVOS em _novas
import cv2,numpy as np,glob,os,sys
src=open('teste_33943.py',encoding='utf-8').read()
sys.argv=['x','25']; cab=src[:src.index("S='C:")]; exec(cab)
cheio=P.preencher; cache={}
def uma(img,alvo,proibido,*a,**k):
    if 'r' not in cache: cache['r']=cheio(img,alvo,proibido,*a,**k); cache['a']=alvo.copy()
    assert (cache['a']==alvo).all(); return cache['r']
P.preencher=uma
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/base_mm30/'
d=glob.glob('W:/2026/Corre*/_site/*/33943 *')[0].replace(chr(92),'/')+'/_novas/'
al=cv2.imread('m_33943_amb_suave.png',0).astype(np.float32)/255; H,W=al.shape; D=25
meio=src[src.index('# regiao dos pes'):src.index('res=descer(a,al,D,1250')]; exec(meio)
fn=src[src.index('def estrutura(res):'):src.index('res=estrutura(res)')]
g_=lambda i:cv2.cvtColor(i,cv2.COLOR_BGR2GRAY).astype(np.float32); ref=None; l=[]
for c in ('Bege','Azul-Marinho','Preto','Marrom','Grafite','Cinza','Marrom-Rato'):
    f=d+('Bege_ambiente_runfj09yp_1_v1.png' if c=='Bege' else c+'_ambiente_recolor_rcmwe0_v1.jpg')
    a=cv2.imdecode(np.fromfile(f,np.uint8),1); assert a.shape[:2]==(H,W)
    if ref is None: ref=a
    else:
        for nm,(y0,y1,x0,x1) in dict(janela=(500,800,600,1100),piso=(1650,1950,900,1900)).items():
            (dx,dy),_=cv2.phaseCorrelate(g_(ref[y0:y1,x0:x1]),g_(a[y0:y1,x0:x1])); assert abs(dx)<0.6 and abs(dy)<0.6,(c,nm,dx,dy)
    res=descer(a,al,D,1250,retalhos=True,pes=pes)
    env={'cv2':cv2,'np':np,'al':al,'a':a,'W':W,'H':H,'D':D}; exec(fn,env); res=env['estrutura'](res)
    alvo=d+c+'_ambiente_descido_v1.png'; assert not os.path.exists(alvo),alvo
    open(alvo,'xb').write(cv2.imencode('.png',res)[1].tobytes()); print('salvo',c,flush=True); l.append((c,res))
x=cv2.imread(S+'33943_amb_descido_25.png'); print('Bege x escolhido',int(np.abs(x.astype(int)-l[0][1]).max()))
def q(i,t,h):
    i=cv2.resize(i,(int(i.shape[1]*h/i.shape[0]),h),interpolation=cv2.INTER_AREA); f=np.full((h+44,i.shape[1],3),255,np.uint8); f[44:]=i
    cv2.putText(f,t,(12,30),0,0.8,(0,0,0),2,cv2.LINE_AA); return f
def fila(v):
    o=[]
    for c in v: o+=[c,np.full((c.shape[0],8,3),60,np.uint8)]
    return np.hstack(o[:-1])
def grade(h,corte,nome):
    t=[q(i[corte],c,h) for c,i in l]
    while len(t)%4: t.append(np.full_like(t[0],255))
    a_,b=fila(t[:4]),fila(t[4:]); cv2.imwrite(S+nome,np.vstack([a_,np.full((8,a_.shape[1],3),60,np.uint8),b]),[1,93])
grade(600,(slice(None),slice(None)),'33943_amb_cores.jpg')
grade(440,(slice(780,1800),slice(150,1750)),'33943_amb_cores_zoom.jpg')
