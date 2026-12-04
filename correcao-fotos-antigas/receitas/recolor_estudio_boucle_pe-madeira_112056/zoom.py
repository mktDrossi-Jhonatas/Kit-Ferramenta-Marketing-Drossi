exec(open('folha.py',encoding='utf-8').read().split("blocos=[]")[0])
A=json.load(open('ajc.json'))
def cr(p,x0,y0,x1,y1,t):
    i=ler(p);H,W=i.shape[:2];c=i[int(y0*H):int(y1*H),int(x0*W):int(x1*W)]
    return q(cv2.resize(c,(700,int(700*c.shape[0]/c.shape[1])),interpolation=cv2.INTER_CUBIC),t,420)
l=[]
for c in ['Grafite','Verde','Off White']:
    fr=d+R[c+'|frente45']; co=A[c] if c in A else d+R[c+'|costas45']
    l.append(fila([cr(fr,.05,.55,.45,.80,c+' frente: base'),cr(fr,.55,.58,.92,.82,c+' frente: braco'),cr(co,.08,.55,.48,.80,c+' costas: base')]))
cv2.imwrite(S+'112056_bordas.jpg',np.vstack(l),[1,93])
