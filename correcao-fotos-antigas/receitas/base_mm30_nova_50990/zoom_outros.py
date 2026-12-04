import cv2,numpy as np,json
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/base_mm30/'
J=json.load(open('outros_mm30.json',encoding='utf-8'))
def pega(pid,tipo,parte):
    v=J[pid]; return v['pasta'].replace(chr(92),'/')+'/'+[i for i in v['itens'] if i['cor']=='Bege' and i['tipo']==tipo and parte in i['rel']][0]['rel']
lista=[('125066 costas','elisa-20','costas45','',(.25,.55,.75,.95)),('31037 costas','elisa-37','costas45','31037',(.25,.55,.75,.95)),('34 costas v2','elisa-34','costas45','31037',(.25,.55,.75,.95)),
 ('125066 ambiente','elisa-20','ambiente','',(.25,.55,.75,.95)),('125330 ambiente','elisa-25','ambiente','',(0,.45,.75,.95)),('33987 puff ambiente','elisa-32','ambiente','',(0,.35,.65,.9)),
 ('34015 puff frente','elisa-38','frente45','',(.1,.5,.9,.98)),('34015 puff ambiente','elisa-38','ambiente','',(.3,.5,.85,.9)),('33943 ambiente','elisa-10','ambiente','',(0,.5,1,.95)),
 ('33943 ambiente v1','elisa-34','ambiente','',(0,.5,1,.95)),('32523 ambiente','elisa-37','ambiente','',(0,.35,1,.85)),('31037 frente','elisa-37','frente45','31037',(.2,.55,.8,.95))]
t=[]
for n,p,tp,parte,(a,b,c,d) in lista:
    f=pega(p,tp,parte); im=cv2.imdecode(np.fromfile(f,np.uint8),1); h,w=im.shape[:2]
    c_=im[int(b*h):int(d*h),int(a*w):int(c*w)]; e=min(700/c_.shape[1],520/c_.shape[0]); c_=cv2.resize(c_,None,fx=e,fy=e,interpolation=cv2.INTER_AREA)
    q=np.full((560,710,3),200,np.uint8); q[36:36+c_.shape[0],:c_.shape[1]]=c_; cv2.putText(q,n,(8,26),0,0.8,(0,0,0),2); t.append(q); print(n,f.split('/')[-1],im.shape)
cv2.imwrite(S+'outros_zoom.jpg',np.vstack([np.hstack(t[k:k+3]) for k in range(0,12,3)]),[1,92])
