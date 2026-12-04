# aplica a costas abaixada (60 px, aprovada) em todas as cores da 50990. salva arquivos NOVOS em _novas (nunca sobrescreve) + folha
import cv2, numpy as np, glob, os
src=open('abaixar_costas.py',encoding='utf-8').read()
corpo=src[src.index('# 1) fundo'):src.index('Ds=[int')]
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/base_mm30/'
def ler(p,f=1): return cv2.imdecode(np.fromfile(p,np.uint8),f)
d=glob.glob('W:/2026/Corre*/_site/*/50990 *')[0].replace(chr(92),'/')
m=ler('../recolor_estudio_giratoria-mm30_50990/m_costas45_suave.png',0).astype(np.float32)/255
fontes={'Bege':'Bege_costas45_2k_5O76QO_banco_v1.jpg'}
for c in ('Azul-Marinho','Cinza','Grafite','Marrom','Marrom-Rato','Preto'): fontes[c]=c+'_costas45_recolor_rcmwy0_v2.jpg'
antes=[];depois=[]
for cor,nome in fontes.items():
    a=ler(d+'/_novas/'+nome); H,W=a.shape[:2]; af=a.astype(np.float32); assert m.shape==(H,W),(cor,a.shape)
    g=dict(globals()); exec(corpo,g); r=g['montar'](60)
    alvo=d+'/_novas/'+cor+'_costas45_abaixada_v1.jpg'
    assert not os.path.exists(alvo),alvo
    ok,b=cv2.imencode('.jpg',r,[1,95]); open(alvo,'xb').write(b.tobytes()); print('salvo',os.path.basename(alvo))
    antes.append((cor,a)); depois.append((cor,r))
def q(i,t,h):
    i=cv2.resize(i,(int(i.shape[1]*h/i.shape[0]),h),interpolation=cv2.INTER_AREA); f=np.full((h+44,i.shape[1],3),255,np.uint8); f[44:]=i
    cv2.putText(f,t,(12,30),0,0.8,(0,0,0),2,cv2.LINE_AA); return f
def fila(l):
    o=[]
    for c in l: o+=[c,np.full((c.shape[0],8,3),60,np.uint8)]
    return np.hstack(o[:-1])
def grade(l,h,crop=None):
    t=[q(i if crop is None else i[crop],n,h) for n,i in l]
    while len(t)%4: t.append(np.full_like(t[0],255))
    a,b=fila(t[:4]),fila(t[4:])
    return np.vstack([a,np.full((8,a.shape[1],3),60,np.uint8),b])
cv2.imwrite(S+'50990_costas_cores_abaixadas.jpg',grade(depois,620),[1,93])
cv2.imwrite(S+'50990_costas_cores_zoom.jpg',grade(depois,420,(slice(1100,1600),slice(450,1700))),[1,93])
cv2.imwrite(S+'50990_costas_cores_antes.jpg',grade(antes,420),[1,92])
x=ler(S+'50990_costas_abaixada_60.jpg'); print('Bege igual a aprovada: dif max',int(np.abs(x.astype(int)-ler(d+'/_novas/Bege_costas45_abaixada_v1.jpg')).max()))
