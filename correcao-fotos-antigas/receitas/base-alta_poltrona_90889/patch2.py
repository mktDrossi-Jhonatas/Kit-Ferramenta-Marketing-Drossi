s=open('cores.py',encoding='utf-8').read()
bar='''    if t=='costas45':
        P=lambda pts:(np.array(pts,np.float32)*2).round().astype(np.int32)
        cv2.fillPoly(f4,[P([(1209,1050),(1779,860),(1779,880),(1630,928),(1325,1031),(1209,1069)])],0)
        cv2.fillPoly(f4,[P([(1250,1105),(1370,1063),(1630,972),(1762,927),(1762,948),(1250,1127)])],0)
        cv2.fillPoly(f4,[P([(1198,1076),(1209,1069.5),(1325,1031),(1630,928),(1779,880),(1800,886),(1801,915),(1762,926),(1630,971),(1370,1062),(1245,1105),(1198,1105)])],1)
'''
s=s.replace("    fr=cv2.resize(f4",bar+"    fr=cv2.resize(f4",1)
open('cores.py','w',encoding='utf-8').write(s)
