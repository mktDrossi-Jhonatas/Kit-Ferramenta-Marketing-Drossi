import cv2,numpy as np,json,urllib.request
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/base_mm30/'
for pid in ('elisa-10','elisa-34'):
    j=json.load(urllib.request.urlopen('http://localhost:3700/api/produto/'+pid)); d=j['dados']['pasta'].replace(chr(92),'/')+'/'
    print(pid,d.split('/')[-2][:60])
    t=[]
    for i in [x for x in j['estado']['final']['itens'] if x['tipo']=='ambiente']:
        im=cv2.imdecode(np.fromfile(d+i['rel'],np.uint8),1); print(' ',i['cor'],i['rel'],im.shape[1])
        im=cv2.resize(im,(620,620),interpolation=cv2.INTER_AREA); f=np.full((654,620,3),255,np.uint8); f[34:]=im
        cv2.putText(f,pid+' '+i['cor'],(8,24),0,0.7,(0,0,0),2); t.append(f)
    while len(t)%4: t.append(np.full_like(t[0],255))
    cv2.imwrite(S+pid+'_amb.jpg',np.vstack([np.hstack(t[k:k+4]) for k in range(0,len(t),4)]),[1,92])
    print(' reuso amb:',[ (k.split('/')[-1],v.split('/')[-1]) for k,v in (j['estado'].get('reaproveitados') or {}).items() if 'ambiente' in k][:3])
