import glob,json,sys,urllib.request
from PIL import Image,ImageDraw
D=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/90282 *')[0]+'/'
f=json.load(urllib.request.urlopen('http://localhost:3700/api/produto/marisa-11'))['estado']['final']['itens']
det=[i for i in f if i['tipo']=='detalhe'];print(len(f),[i['rel'] for i in det])
im=Image.new('RGB',(3200,1600),'white');d=ImageDraw.Draw(im)
for k,i in enumerate(det):
    x,y=k%4*800,k//4*800
    im.paste(Image.open(D+i['rel']).convert('RGB').resize((800,800),Image.LANCZOS),(x,y));d.rectangle((x,y,x+799,y+799),outline=(190,190,190),width=2)
im.save(sys.argv[1],quality=92)
