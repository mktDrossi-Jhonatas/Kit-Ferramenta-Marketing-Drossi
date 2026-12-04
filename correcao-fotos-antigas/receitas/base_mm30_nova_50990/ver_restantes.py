import cv2,numpy as np,json,urllib.request
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/base_mm30/'
for pid in ('elisa-2','elisa-37'):
    j=json.load(urllib.request.urlopen('http://localhost:3700/api/produto/'+pid)); d=j['dados']['pasta'].replace(chr(92),'/')+'/'
    it=j['estado']['final']['itens']; c={}
    for i in it: c[i['tipo']]=c.get(i['tipo'],0)+1
    print(pid,c)
    for tipo in ('ambiente','kit','frente45'):
        t=[]
        for i in [x for x in it if x['tipo']==tipo]:
            im=cv2.imdecode(np.fromfile(d+i['rel'],np.uint8),1); print(' ',tipo,i['cor'],i.get('comp',''),i['rel'],im.shape[1])
            im=cv2.resize(im,(int(im.shape[1]*620/im.shape[0]),620),interpolation=cv2.INTER_AREA); f=np.full((654,im.shape[1],3),255,np.uint8); f[34:]=im
            cv2.putText(f,i['cor']+' '+i.get('comp',''),(8,24),0,0.7,(0,0,0),2); t.append(f)
        if not t: continue
        w=max(x.shape[1] for x in t); t=[np.hstack([x,np.full((654,w-x.shape[1],3),255,np.uint8)]) for x in t]
        while len(t)%4: t.append(np.full_like(t[0],255))
        cv2.imwrite(S+'%s_%s.jpg'%(pid,tipo),np.vstack([np.hstack(t[k:k+4]) for k in range(0,len(t),4)]),[1,92])
