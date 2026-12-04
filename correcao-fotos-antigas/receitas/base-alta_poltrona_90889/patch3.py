s=open('kits.py',encoding='utf-8').read()
a=s.index("TEC=cv2.GaussianBlur(_s"); b=s.index("def preparar(caminho,nuc)")
novo='''# soma as mascaras de couro e ferro do recolor: o brilho claro do braco nao pode virar fundo
_m=np.asarray(Image.open('previas/masc_frente45.png').convert('L').resize((2048,2048)))
_f=np.asarray(Image.open('previas/ferro_frente45.png').convert('L').resize((2048,2048)))
_s=np.maximum(_s,np.maximum(_m,_f))
TEC=cv2.GaussianBlur(_s,(0,0),1).astype(np.float32)/255
Image.fromarray(_s).resize((700,700)).save('previas/silhueta.jpg')
'''
s=s[:a]+novo+s[b:]
open('kits.py','w',encoding='utf-8').write(s)
