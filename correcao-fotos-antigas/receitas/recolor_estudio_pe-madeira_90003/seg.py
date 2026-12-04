# a mascara local do app veio limpa, so 2-3 px para dentro: abre 5 px, tira a madeira (b alto); o contorno.py encosta na borda real
import json,glob,numpy as np,cv2
from PIL import Image
d=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/90003 *')[0]+'/'
E=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
for t,f in json.load(open('fontes.json')).items():
    rgb=np.array(Image.open(d+f).convert('RGB'));L=cv2.cvtColor(rgb.astype(np.float32)/255,cv2.COLOR_RGB2LAB)
    m=(np.array(Image.open(f'm_{t}_orig.png').convert('L').resize((rgb.shape[1],rgb.shape[0])))>127).astype(np.uint8)
    o=cv2.dilate(m,E(7));madeira=((L[...,2]>26)|(L[...,0]<22)).astype(np.uint8)
    o[(madeira>0)]=0
    if t=='frente45':
        # travessa direita: a madeira clara passa no corte geral; na faixa da travessa usa b>17 e corta tudo abaixo da borda
        pts=[(1388,1418),(1445,1360),(1500,1305),(1550,1258),(1600,1210),(1685,1132),(1707,1116),(1745,1090)]
        def abaixo(dy):
            r=np.zeros_like(o);cv2.fillPoly(r,[np.array([(x,y+dy) for x,y in pts]+[(1760,1600),(1300,1600)],np.int32)],1);return r>0
        o[abaixo(-18)&(L[...,2]>17)]=0;o[abaixo(9)]=0
    if t=='costas45':
        # travessa esquerda das costas: mesma regra, com a borda do tecido medida na foto
        pts=[(180,1078),(207,1087),(280,1112),(380,1150),(480,1190),(580,1227),(680,1265),(780,1303),(860,1336),(878,1340)]
        def abaixo2(dy):
            r=np.zeros_like(o);cv2.fillPoly(r,[np.array([(x,y+dy) for x,y in pts]+[(878,1480),(150,1480)],np.int32)],1);return r>0
        o[abaixo2(-16)&(L[...,2]>19)]=0;o[abaixo2(5)]=0
    if t=='frente45':
        # travessa da frente: corta tudo abaixo da borda do tecido medida na foto
        pf=[(345,1253),(391,1262),(442,1271),(455,1279),(475,1281),(518,1289),(569,1300),(620,1311),(671,1322),(722,1333),(773,1345),(824,1356),(871,1365),(922,1374),(973,1385),(1024,1396),(1075,1406),(1126,1416),(1159,1424),(1177,1429),(1187,1433),(1202,1434),(1208,1430),(1218,1434),(1253,1442),(1304,1452),(1330,1456),(1340,1456),(1350,1454),(1357,1448),(1364,1439),(1376,1427),(1388,1415)]
        r=np.zeros_like(o);cv2.fillPoly(r,[np.array([(x,y+3) for x,y in pf]+[(1388,1600),(345,1600)],np.int32)],1);o[r>0]=0
    o=cv2.morphologyEx(o,cv2.MORPH_OPEN,E(3))
    n,lab,st,_=cv2.connectedComponentsWithStats(o)
    o=np.isin(lab,[i for i in range(1,n) if st[i,4]>3000]).astype(np.uint8)
    Image.fromarray(o*255).save(f'm_{t}_seg.png')
