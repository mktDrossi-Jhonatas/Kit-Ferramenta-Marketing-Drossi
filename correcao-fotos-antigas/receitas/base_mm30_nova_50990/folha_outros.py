# folha por anuncio com as fotos Bege da final
import cv2,numpy as np,json
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/base_mm30/'
J=json.load(open('outros_mm30.json',encoding='utf-8'))
linhas=[]
for pid,v in J.items():
    d=v['pasta'].replace(chr(92),'/')+'/'
    it=[i for i in v['itens'] if i['cor']=='Bege' and i['tipo']!='detalhe']+[i for i in v['itens'] if i['cor']=='Bege' and i['tipo']=='detalhe'][:1]
    ts=[]
    for i in it[:11]:
        im=cv2.imdecode(np.fromfile(d+i['rel'],np.uint8),cv2.IMREAD_REDUCED_COLOR_2)
        h,w=im.shape[:2]; e=360/max(h,w); im=cv2.resize(im,(int(w*e),int(h*e)),interpolation=cv2.INTER_AREA)
        f=np.full((390,366,3),200,np.uint8); f[30:30+im.shape[0],:im.shape[1]]=im
        cv2.putText(f,i['tipo']+' '+str(i.get('comp','') or ''),(6,21),0,0.55,(0,0,0),1,cv2.LINE_AA); ts.append(f)
        print(pid,i['tipo'],i.get('comp',''),i['rel'],im.shape[1],im.shape[0])
    while len(ts)%6: ts.append(np.full((390,366,3),255,np.uint8))
    for k in range(0,len(ts),6):
        l=np.hstack(ts[k:k+6]); 
        if k==0:
            cab=np.full((40,l.shape[1],3),60,np.uint8); cv2.putText(cab,pid+' / '+d.split('/')[-2].split(' ')[0],(10,28),0,0.8,(255,255,255),2); l=np.vstack([cab,l])
        linhas.append((pid,l))
for nome,ids in (('outros_a',['elisa-20','elisa-25','elisa-32','elisa-38']),('outros_b',['elisa-10','elisa-34','elisa-37'])):
    cv2.imwrite(S+nome+'.jpg',np.vstack([l for p,l in linhas if p in ids]),[1,90])
