s=open('cores.py',encoding='utf-8').read()
bar='''    if t=='frente45':
        P=lambda pts:(np.array(pts,np.float32)*2).round().astype(np.int32)
        cv2.fillPoly(f4,[P([(262,855),(776,1042),(776,1070),(279,887),(262,889)])],0)
        cv2.fillPoly(f4,[P([(274,927),(735,1105),(735,1126),(274,947)])],0)
        cv2.fillPoly(f4,[P([(258,893),(279,887.5),(440,946.5),(774,1071),(781,1077),(762,1102),(735,1103),(440,990),(272,925),(258,925)])],1)
'''
s=s.replace("    fr=cv2.resize(f4",bar+"    fr=cv2.resize(f4",1)
side='''        if t=='frente45':
            pol=np.zeros((2048,2048),np.uint8)
            cv2.fillPoly(pol,[np.array([(262,625),(771,757),(782,1330),(262,1150)],np.int32)],1)
            w_=((pol>0)&(m>.9)&(fr[...,0]<.05)).astype(np.float32)
            LB=lab(novo);Ln=LB[...,0]
            low=cv2.GaussianBlur(Ln*w_,(0,0),22)/np.maximum(cv2.GaussianBlur(w_,(0,0),22),1e-3)
            alvo=np.percentile(Ln[w_>0],85)
            suave=cv2.GaussianBlur(pol.astype(np.float32),(0,0),6)*m
            LB[...,0]=np.clip(Ln+np.maximum(alvo-low,0)*.75*suave,0,100)
            novo=tor(LB)
'''
s=s.replace("        o=base*(1-m[...,None])",side+"        o=base*(1-m[...,None])",1)
open('cores.py','w',encoding='utf-8').write(s)
