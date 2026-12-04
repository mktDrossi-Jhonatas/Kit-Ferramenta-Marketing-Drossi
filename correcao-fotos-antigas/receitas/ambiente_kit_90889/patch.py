s=open('cores2.py',encoding='utf-8').read()
s=s.replace("{'Bege':.50,'Branco':.58}","{'Bege':.52,'Branco':.66}")
s=s.replace("    o=np.clip(o,0,None)\n",'''    o=np.clip(o,0,None)
    if c in('Bege','Branco'):
        # claro: tom unico (sem lado cinza-rosado) e sombra mais aberta
        L_=o@Y; ref=np.median(L_[E]); L_=ref*np.power(np.maximum(L_,0)/ref,.68)
        cor=T/(T@Y)
        if c=='Branco': cor=cor*.35+np.array([1.02,1.0,.95])*.65
        fundo=np.clip(L_/ref,0,1.2)[...,None]
        cor=cor*(.9+.1*fundo)+(np.array([1.08,.99,.86])*(1-np.clip(fundo,0,1)))*.1
        o=L_[...,None]*cor/ (cor@Y)[...,None]
''')
open('cores2.py','w',encoding='utf-8').write(s)
