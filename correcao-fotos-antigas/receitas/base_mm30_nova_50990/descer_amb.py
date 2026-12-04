# ambientes: DESCE o estofado inteiro D px, sem mudar proporcoes; o que aparece por cima e preenchido espelhando o fundo de cima
import cv2, numpy as np
def descer(a,m,D,ymin,movel=None,m_movel=None,frente=None,retalhos=False,movel_reto=None,pes=None):
    # pes: (x0,y0,x1,y1) onde estao os pes, para a sombra nova nao pegar o piso
    # movel/m_movel: estofado completado atras de um objeto; frente: mascara 0..1 do objeto que fica na frente
    H,W=a.shape[:2]; k=W/2048; af=a.astype(np.float32)
    t8=(m>0.02).astype(np.uint8); tirar=cv2.dilate(t8,np.ones((5,5),np.uint8))>0
    for d in range(1,max(3,int(8*k))): tirar[:-d]|=t8[d:]>0          # faixa extra acima (borda que a mascara nao pega)
    Y=np.arange(H)[:,None]
    topo=np.maximum.accumulate(np.where(~tirar,Y,0),axis=0)          # ultima linha de fundo acima de cada pixel
    ys=np.clip(topo-(Y-topo)+1,0,H-1); X=np.arange(W)[None,:]
    ys=np.where(tirar[ys,X],topo,ys)                                 # se o espelho cair dentro do movel, repete a linha de borda
    esp=af[ys,X]
    esp=np.where(tirar[...,None],cv2.GaussianBlur(esp,(3,1),0),af)   # tira riscos verticais de 1 px
    peso=np.maximum(cv2.GaussianBlur(tirar.astype(np.float32),(0,0),0.8),tirar)[...,None]
    limpo=af*(1-peso)+esp*peso
    M=np.float32([[1,0,0],[0,1,D]])
    if retalhos:   # so a faixa que fica a mostra, preenchida com retalhos reais da vizinhanca
        from preencher import preencher
        novo=cv2.warpAffine(m if m_movel is None else m_movel,M,(W,H))
        obj=np.zeros((H,W),bool) if frente is None else frente>0.02
        vis=tirar&(novo<0.995)&~obj
        vis=(cv2.dilate(vis.astype(np.uint8),np.ones((3,3),np.uint8))>0)&tirar&~obj
        x0,x1=np.where(vis.any(0))[0][[0,-1]]; y0,y1=np.where(vis.any(1))[0][[0,-1]]
        c=(slice(max(y0-200,0),min(y1+200,H)),slice(max(x0-200,0),min(x1+200,W)))
        zona=np.zeros((H,W),bool); tx=np.zeros((H,W),np.float32)
        if movel_reto is not None:                      # movel de linhas retas atras: refeito pela geometria, retalhos so na parede
            tx,zona=movel_reto(a)
            vis_m=vis&zona; vis=vis&~zona
        pr,n=preencher(a[c],vis[c],(tirar&~vis)[c]|obj[c]|(cv2.dilate(zona.astype(np.uint8),np.ones((5,5),np.uint8))>0)[c])
        limpo=limpo.copy(); alvo_=limpo[c]; alvo_[vis[c]]=pr[vis[c]]
        if movel_reto is not None: limpo[vis_m]=tx[vis_m]
        print('retalhos',n,'px',int(vis.sum()))
    mv=lambda x:cv2.warpAffine(x,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    md=mv(m if m_movel is None else m_movel)
    lab=cv2.cvtColor(af/255,cv2.COLOR_BGR2LAB)
    mad=((np.hypot(lab[...,1],lab[...,2])>20)&(lab[...,0]<62)&(~tirar)).astype(np.uint8); mad[:int(ymin)]=0
    if isinstance(pes,np.ndarray): mad&=(pes>0).astype(np.uint8)
    elif pes: cx=np.zeros_like(mad); cx[pes[1]:pes[3],pes[0]:pes[2]]=1; mad&=cx
    n,lb,st,_=cv2.connectedComponentsWithStats(cv2.morphologyEx(mad,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)))
    mad=cv2.GaussianBlur(np.isin(lb,[j for j in range(1,n) if st[j,4]>2500*k*k]).astype(np.float32),(0,0),max(0.6,k))
    sombra=cv2.GaussianBlur(cv2.warpAffine(md,np.float32([[1,0,0],[0,1,20*k]]),(W,H)),(0,0),11*k)
    res=limpo*(1-0.45*sombra*mad*(1-md))[...,None]
    res=res*(1-md[...,None])+mv(af if movel is None else movel.astype(np.float32))*md[...,None]
    if frente is not None: res=res*(1-frente[...,None])+af*frente[...,None]
    return np.clip(res+0.5,0,255).astype(np.uint8)
