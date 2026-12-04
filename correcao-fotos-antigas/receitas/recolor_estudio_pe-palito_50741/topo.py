# alisa o topo do encosto (tira as costuras do capitone e as ondulacoes) da foto de costas da Elisa 32349 -> costas lisa
import glob,numpy as np,cv2
from PIL import Image
from scipy.ndimage import median_filter,map_coordinates,gaussian_filter1d
from scipy.interpolate import PchipInterpolator
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/m50741/'
e=glob.glob('W:/2026/Dmov/Corre*Fotos/Elisa/32349 *')[0]
im=np.array(Image.open(e+'/_enviadas/DEFINIDO-COSTA.jpg').convert('RGB')).astype(np.float32);H,W=im.shape[:2]
sm=np.array([(767,548),(830,543),(880,538),(980,527),(1047,522),(1130,515),(1213,508),(1300,499),(1400,488),(1533,478),(1617,472),(1700,465),(1800,457)],float)
tp=np.array([(730,512),(780,505),(880,496.5),(1013,487),(1113,480),(1250,470),(1383,458),(1517,447),(1650,436.5),(1750,431.5),(1800,432)],float)
cs=np.polyfit(sm[:,0],sm[:,1],3)
x0,x1=748,1802;xs=np.arange(x0,x1)
s=np.polyval(cs,xs);t=gaussian_filter1d(PchipInterpolator(tp[:,0],tp[:,1])(xs),14,mode='nearest')
# faixa "desentortada": v=0 na silhueta, v=1 logo acima do debrum
nv=64;v=np.linspace(0.10,1.0,nv)
Y=(t[None,:]+v[:,None]*((s-5)-t)[None,:]);X=np.tile(xs,(nv,1)).astype(float)
f=np.stack([map_coordinates(im[...,c],[Y,X],order=3,mode='nearest') for c in range(3)],-1)
ext=np.pad(f,((0,0),(90,90),(0,0)),mode='reflect')
med=gaussian_filter1d(median_filter(ext,size=(1,141,1)),12,axis=1)[:,90:-90]
yy,xx=np.mgrid[0:H,0:W]
tt=np.interp(xx,xs,t);ss=np.interp(xx,xs,s)
vv=(yy-tt)/np.maximum(ss-5-tt,1)
vi=np.clip((vv-v[0])/(v[-1]-v[0])*(nv-1),0,nv-1)
novo=np.stack([map_coordinates(med[...,c],[vi,np.clip(xx-x0,0,x1-x0-1)],order=1,mode='nearest') for c in range(3)],-1)
# grao fino da propria foto (trecho liso do encosto)
g=im[640:760,1150:1450];g=g-cv2.GaussianBlur(g,(0,0),1.6)
g=np.tile(g,(H//120+1,W//300+1,1))[:H,:W]
novo+=g*0.7
# fundo acima da silhueta nova: amostra logo acima
fy=np.clip(tt-16,0,H-1);fundo=np.stack([map_coordinates(cv2.GaussianBlur(im[...,c],(0,0),1.0),[fy+np.minimum(yy-tt,0)*0.15,xx],order=1) for c in range(3)],-1)
# sombreado suave na quina de cima, como no resto da silhueta
alfa=np.clip(yy-tt+0.5,0,1)[...,None]
alvo=fundo*(1-alfa)+novo*alfa
faixa=((yy>=tt-14)&(yy<=ss-4)).astype(np.float32)
faixa=cv2.GaussianBlur(faixa,(0,0),1.2)*np.clip((xx-x0)/40,0,1)*np.clip((x1-xx)/40,0,1)
out=np.clip(im*(1-faixa[...,None])+alvo*faixa[...,None],0,255)
Image.fromarray(np.round(out).astype(np.uint8)).save(S+'costas_lisa.jpg',quality=95,subsampling=0)
a=Image.fromarray(im.astype(np.uint8));b=Image.fromarray(np.round(out).astype(np.uint8))
F=Image.new('RGB',(1950,1230),'red')
for k,q in enumerate((a,b)):F.paste(q.crop((560,400,1880,800)).resize((1950,591),1),(0,k*620))
F.save(S+'cmp_topo.jpg',quality=94)
# marquinhas que sobraram em cima do debrum: refaz o debrum so nesses pontos, com a mediana ao longo da propria linha
base=out.copy();xs2=np.arange(790,1790);L=base.mean(2)
of=np.arange(-8,8.1,0.5);pr=map_coordinates(L,[np.polyval(cs,xs2)[None,:]+of[:,None],np.tile(xs2,(len(of),1)).astype(float)],order=1)
y0=np.polyval(cs,xs2)+of[pr.argmin(0)];c2=np.polyfit(xs2,median_filter(y0,61),4)
dv=np.arange(-12,10.1,1.0);X=np.tile(xs2,(len(dv),1)).astype(float);Y=np.polyval(c2,X)+dv[:,None]
st=np.stack([map_coordinates(base[...,c],[Y,X],order=3) for c in range(3)],-1)
md=gaussian_filter1d(median_filter(st,size=(1,71,1)),2,axis=1)
dd=yy-np.polyval(c2,xx);iv=np.clip(dd-dv[0],0,len(dv)-1);ix=np.clip(xx-xs2[0],0,len(xs2)-1)
nv2=np.stack([map_coordinates(md[...,c],[iv,ix],order=1) for c in range(3)],-1)+g*0.5
peso=sum(np.exp(-(((xx-p)/30.0)**4)) for p in (980,1176,1535,1690))
peso=np.clip(peso,0,1)*np.clip((dd+11)/3,0,1)*np.clip((8-dd)/3,0,1)
out=np.clip(base*(1-peso[...,None])+nv2*peso[...,None],0,255)
Image.fromarray(np.round(out).astype(np.uint8)).save(S+'costas_lisa.jpg',quality=95,subsampling=0)
b=Image.fromarray(np.round(out).astype(np.uint8))
F.paste(b.crop((560,400,1880,800)).resize((1950,591),1),(0,620));F.save(S+'cmp_topo.jpg',quality=94)
F2=Image.new('RGB',(2000,700),'red')
for k,(x,y) in enumerate([(930,470),(1480,420)]):F2.paste(b.crop((x,y,x+250,y+130)).resize((1000,520),1),(k*1005,0))
F2.save(S+'zoom.jpg',quality=94)
