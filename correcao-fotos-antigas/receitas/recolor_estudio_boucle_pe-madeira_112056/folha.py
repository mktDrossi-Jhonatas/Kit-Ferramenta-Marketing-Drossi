import cv2,numpy as np,glob,json
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/k112056/'
def ler(p,f=1): return cv2.imdecode(np.fromfile(p,np.uint8),f)
d=glob.glob('W:/2026/Corre*/_site/Marisa/112056 *')[0].replace(chr(92),'/')+'/'
F=json.load(open('fontes.json')); R=json.load(open('rec.json'))
for t in F: R['Bege|'+t]=F[t]
B=json.load(open('C:/Users/USER/Downloads/d Rossi · Studio_files/recolor-estofado/banco/banco_cores.json',encoding='utf-8'))['tecidos']['Boucle']['cores']
M={'frente45':'m_frente45_suave.png','costas45':'../../data/mascaras/elisa-50___novas_Bege_costas45_aberto_runVaGEeZ_1_v1.png.png'}
def med(i,m):
    lab=cv2.cvtColor(i.astype(np.float32)/255,cv2.COLOR_BGR2LAB); k=cv2.resize(m,(i.shape[1],i.shape[0]))>230
    return [round(float(np.median(lab[...,c][k])),1) for c in range(3)]
def q(i,t,h):
    i=cv2.resize(i,(int(i.shape[1]*h/i.shape[0]),h),interpolation=cv2.INTER_AREA); f=np.full((h+40,i.shape[1],3),255,np.uint8); f[40:]=i
    cv2.putText(f,t,(8,28),0,0.7,(0,0,0),2,cv2.LINE_AA); return f
def fila(l):
    o=[]
    for c in l: o+=[c,np.full((c.shape[0],8,3),60,np.uint8)]
    return np.hstack(o[:-1])
blocos=[]
cores=['Bege','Off White','Cinza','Grafite','Mostarda','Pistache','Terra','Verde']
for c in cores:
    fr=ler(d+R[c+'|frente45']); A=json.load(open('ajc.json')); co=ler(A[c] if c in A else d+R[c+'|costas45']); st=ler(d+c+'/foto_02.jpg')
    lf=med(fr,ler(M['frente45'],0)); lc=med(co,ler(M['costas45'],0))
    print(c,'frente',lf,'costas',lc,'banco',B.get(c,{}).get('bases',{}).get('PRETO',{}).get('perfil',{}).get('lab'))
    blocos.append(fila([q(st,c+' - site',430),q(fr,c+' - frente',430),q(co,c+' - costas',430)]))
W=max(b.shape[1] for b in blocos)
blocos=[np.pad(b,((0,8),(0,W-b.shape[1]),(0,0)),constant_values=60) for b in blocos]
cv2.imwrite(S+'112056_cores.jpg',np.vstack([np.hstack([blocos[k],np.full((blocos[k].shape[0],24,3),60,np.uint8),blocos[k+1]]) for k in range(0,8,2)]),[1,92])
