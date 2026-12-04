# compara as costas de origem e as copias nos outros anuncios
import cv2,numpy as np,json,glob,urllib.request
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/base_mm30/'
imgs={}
for pid in ('elisa-20','elisa-25','elisa-2','elisa-10','elisa-34','elisa-37'):
    j=json.load(urllib.request.urlopen('http://localhost:3700/api/produto/'+pid)); d=j['dados']['pasta'].replace(chr(92),'/')+'/'
    for i in j['estado']['final']['itens']:
        if i['tipo']=='costas45' and 'sofa' not in i['rel']:
            im=cv2.imdecode(np.fromfile(d+i['rel'],np.uint8),1); imgs[(pid,i['cor'])]=(d+i['rel'],im)
json.dump({p+'|'+c:v[0] for (p,c),v in imgs.items()},open('costas_fontes.json','w',encoding='utf-8'),indent=1,ensure_ascii=False)
g=lambda i:cv2.cvtColor(cv2.resize(i,(1024,1024)),cv2.COLOR_BGR2GRAY).astype(np.float32)
def dif(a,b):  # bordas da madeira/fundo: so a metade de baixo
    ea=cv2.Canny(g(a).astype(np.uint8),60,140)[660:]; eb=cv2.Canny(g(b).astype(np.uint8),60,140)[660:]
    k=np.ones((5,5),np.uint8); return round(float((ea&cv2.dilate(eb,k)).sum()/max(ea.sum(),1)),2)
for (p,c),(f,im) in imgs.items():
    src='elisa-20' if p in('elisa-20','elisa-25') else 'elisa-2'
    r=imgs.get((src,c)); b=imgs[(src,'Bege')][1]
    igual='' if r is None else ('IGUAL' if r[1].shape==im.shape and np.abs(r[1].astype(int)-im).mean()<0.6 else 'dif %.1f'%np.abs(cv2.resize(r[1],(1024,1024)).astype(int)-cv2.resize(im,(1024,1024))).mean())
    print(p,c,im.shape[0],f.split('/')[-1],'| mesma forma que Bege da origem:',dif(im,b),'| copia:',igual)
