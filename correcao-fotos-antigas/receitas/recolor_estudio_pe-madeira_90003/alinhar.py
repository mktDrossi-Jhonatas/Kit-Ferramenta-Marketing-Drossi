# alinha a emenda ondulada entre tecido e travessa direita: desloca na vertical so a faixa da borda ate uma curva lisa
import numpy as np,cv2
from PIL import Image
from scipy.ndimage import gaussian_filter1d,map_coordinates
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/m90003/'
a=np.array(Image.open(S+'Bege_frente45_banco.jpg').convert('RGB')).astype(np.float32)
m=np.array(Image.open('m_frente45_suave.png').convert('L')).astype(np.float32)
H,W=m.shape;x0,x1=1392,1692;xs=np.arange(x0,x1)
def borda(x):
    ys=np.arange(950,1480);v=m[ys,x]>127;i=np.where(v)[0][-1]
    return ys[i]+(m[ys[i],x]-127.5)/max(m[ys[i],x]-m[ys[i]+1,x],1)
b=np.array([borda(x) for x in xs])
w=np.ones(len(xs))
for _ in range(8):
    p=np.polyfit(xs,b,2,w=w);r=b-np.polyval(p,xs);w=1/np.maximum(np.abs(r),0.7)
fit=np.polyval(p,xs);d=gaussian_filter1d(b-fit,0.8)
t=np.clip(np.minimum(xs-x0,x1-1-xs)/30,0,1);d=d*t*t*(3-2*t)
print('desvio max',round(float(np.abs(d).max()),1),'medio',round(float(np.abs(d).mean()),1))
yy,xx=np.mgrid[0:H,x0:x1].astype(np.float64)
dist=np.abs(yy-fit[None,:]);q=np.clip((48-dist)/38,0,1);q=q*q*(3-2*q)
src=yy+d[None,:]*q
for ch in range(3): a[:,x0:x1,ch]=map_coordinates(a[...,ch],[src,xx],order=3,mode='nearest')
m[:,x0:x1]=map_coordinates(m,[src,xx],order=1,mode='nearest')
Image.fromarray(np.clip(np.round(a),0,255).astype(np.uint8)).save(S+'Bege_frente45_alinhada.jpg',quality=95,subsampling=0)
Image.fromarray(np.clip(np.round(m),0,255).astype(np.uint8)).save('m_frente45_alinhada.png')
box=(1330,1030,1750,1450);z=Image.new('RGB',(1690,840),'red')
for k,n in enumerate(['Bege_frente45_banco.jpg','Bege_frente45_alinhada.jpg']): z.paste(Image.open(S+n).crop(box).resize((840,840),Image.LANCZOS),(k*850,0))
z.save(S+'ver_alinha.jpg',quality=93)
