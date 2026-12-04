import cv2,numpy as np,json,urllib.request
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/base_mm30/'
j=json.load(urllib.request.urlopen('http://localhost:3700/api/produto/elisa-38')); d=j['dados']['pasta'].replace(chr(92),'/')+'/'
it=j['estado']['final']['itens']
def folha(tipo,nome,corte=None,h=480):
    t=[]
    for i in [x for x in it if x['tipo']==tipo]:
        im=cv2.imdecode(np.fromfile(d+i['rel'],np.uint8),1); H,W=im.shape[:2]; print(tipo,i['cor'],i['rel'],W)
        if corte: im=im[int(H*corte[1]):int(H*corte[3]),int(W*corte[0]):int(W*corte[2])]
        im=cv2.resize(im,(int(im.shape[1]*h/im.shape[0]),h),interpolation=cv2.INTER_AREA); f=np.full((h+34,im.shape[1],3),255,np.uint8); f[34:]=im
        cv2.putText(f,i['cor'],(8,24),0,0.7,(0,0,0),2); t.append(f)
    while len(t)%4: t.append(np.full_like(t[0],255))
    cv2.imwrite(S+nome,np.vstack([np.hstack(t[k:k+4]) for k in range(0,len(t),4)]),[1,92])
folha('ambiente','34015_amb.jpg'); folha('frente45','34015_frente.jpg'); folha('kit','34015_kit.jpg')
