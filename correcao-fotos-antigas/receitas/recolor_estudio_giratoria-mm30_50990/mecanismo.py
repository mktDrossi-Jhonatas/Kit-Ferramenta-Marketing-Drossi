# separa a madeira no centro da base (costas) e desenha o mecanismo preto da peca real. uso: python mecanismo.py entrada saida
import sys,glob,numpy as np,cv2
from PIL import Image
from scipy.ndimage import map_coordinates
im=np.array(Image.open((glob.glob(sys.argv[1]) or [sys.argv[1]])[0]).convert('RGB')).astype(np.float32);H,W=im.shape[:2]
cob=np.array(Image.open('m_costas45_suave.png').convert('L')).astype(np.float32)/255
S=6;x0,y0,x1,y1=1030,1235,1220,1375;w,h=(x1-x0)*S,(y1-y0)*S
Y,X=np.mgrid[y0*S:y1*S,x0*S:x1*S].astype(np.float64);X=(X+.5)/S-.5;Y=(Y+.5)/S-.5
base=np.stack([map_coordinates(im[...,k],[Y,X],order=3,mode='nearest') for k in range(3)],-1)
def poli(p,suave=0.0):
    m=np.zeros((h,w),np.uint8);q=np.round((np.array(p,float)-(x0,y0)+0.5)*S*16-8).astype(np.int32);cv2.fillPoly(m,[q],255,cv2.LINE_AA,4)
    return m.astype(np.float32)/255
def poe(dst,a,cor): return dst*(1-a[...,None])+cor*a[...,None]
rng=np.random.default_rng(3);ruido=cv2.GaussianBlur(rng.normal(0,1,(h,w)).astype(np.float32),(0,0),S*0.55);ruido/=ruido.std()
out=base.copy()
# 1) vao entre as duas pecas de madeira: fundo + continuacao do pe de tras
vao=poli([(1087,1270),(1163,1255),(1163,1339),(1118,1339),(1088,1335),(1087,1326)])
rampa=np.clip((1338.5-Y)/5.0,0,1);vao=vao*rampa
# fundo: continua o que ha logo abaixo (mesma coluna), com sombra leve junto do assento
linha=np.stack([map_coordinates(im[...,k],[np.full_like(X,1343.0),np.minimum(X,1112.0)],order=1) for k in range(3)],-1)
linha=cv2.GaussianBlur(linha.astype(np.float32),(0,0),S*2)
sombra=np.clip((1322-Y)/36,0,1)[...,None]
enchimento=linha-sombra*24+ruido[...,None]*0.9
# pe de tras: espelha o trecho de baixo na direcao do pe, para emendar sem degrau
yr=2*1339.0-Y;pe=np.stack([map_coordinates(im[...,k],[yr,X+0.29*(yr-Y)],order=3,mode='nearest') for k in range(3)],-1)
pe*=np.clip(1.0-(1333-Y)/80,0.5,1.0)[...,None]
tras=poli([(1121-0.31*68,1270),(1163,1262),(1163,1342),(1121.8,1342)])
out=poe(out,vao,poe(enchimento,tras,pe))
preto=np.array([17,13,11],np.float32);luz=np.array([62,55,50],np.float32)
def metal(a,tom): 
    global out; out=poe(out,a,tom+ruido[...,None]*1.6)
# 2) chapa sob o assento e duas travessas finas
metal(poli([(1084,1280),(1168,1262),(1168,1275.5),(1146,1280),(1139,1285),(1112,1290),(1105,1291),(1084,1293)]),preto)
metal(poli([(1087,1299.5),(1108,1297),(1132,1293.5),(1163,1287),(1163,1293),(1132,1299.5),(1108,1302.8),(1087,1305)]),preto)
metal(poli([(1087,1312.5),(1112,1310.5),(1140,1307),(1163,1303),(1163,1310.5),(1140,1314.2),(1112,1317),(1087,1319)]),preto)
for p in ([(1089,1299.6),(1108,1297.2),(1132,1293.7),(1161,1287.6),(1161,1288.8),(1132,1295),(1108,1298.5),(1089,1300.9)],[(1089,1312.6),(1112,1310.6),(1140,1307.2),(1161,1303.6),(1161,1304.8),(1140,1308.5),(1112,1311.9),(1089,1313.9)]):
    metal(poli(p)*0.8,luz)
# 3) chapas laterais fixadas na madeira
esq=[(1070,1288),(1091,1284),(1092.5,1286),(1092.5,1322),(1090,1325.5),(1074,1340.5),(1071,1339),(1070,1336)]
dire=[(1158,1268),(1182,1263),(1183.5,1266),(1183.5,1329),(1181,1332.5),(1166,1330.5),(1158,1324)]
for p in (esq,dire):
    # sombra fina da chapa sobre a madeira
    s=cv2.GaussianBlur(poli([(x+2.2,y+2.0) for x,y in p]),(0,0),S*1.4);out=out*(1-0.30*s*(1-poli(p)))[...,None]
    metal(poli(p),preto+np.clip((Y-1270)/90,0,1)[...,None]*6)
metal(poli([(1070.3,1289),(1071.4,1288.7),(1071.4,1333),(1070.3,1332.6)])*0.45,luz)
metal(poli([(1158.3,1269),(1159.5,1268.7),(1159.5,1324),(1158.3,1323.5)])*0.45,luz)
for cx,cy in ((1080,1317),(1172,1310)):
    d=np.hypot(X-cx,(Y-cy)*1.05);metal(np.clip((3.0-d)*1.6,0,1)*0.9,luz);metal(np.clip((1.5-d)*2,0,1),preto)
# volta para o tamanho original, sem passar por cima do estofado
peq=cv2.resize(out.astype(np.float32),(x1-x0,y1-y0),interpolation=cv2.INTER_AREA)
orig=cv2.resize(base.astype(np.float32),(x1-x0,y1-y0),interpolation=cv2.INTER_AREA)
delta=cv2.GaussianBlur(peq-orig,(0,0),0.45)*(1-cob[y0:y1,x0:x1])[...,None]
# sombra do assento sobre o mecanismo, logo abaixo da costura
res=im.copy();res[y0:y1,x0:x1]=np.clip(res[y0:y1,x0:x1]+delta,0,255)
Image.fromarray(np.round(res).astype(np.uint8)).save(sys.argv[2],quality=95,subsampling=0)
S2='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/base_mm30/'
z=Image.new('RGB',(2810,1200),'red')
for k,a in enumerate((im,res)): z.paste(Image.fromarray(np.round(a).astype(np.uint8)).crop((950,1200,1300,1400)).resize((1400,800),Image.LANCZOS),(k*1410,0))
z.crop((0,0,2810,800)).save(S2+'teste_zoom.jpg',quality=95)
