from PIL import Image
import glob
p=glob.glob('W:/2026/Dmov/*/Marisa/90889*/Whisky/foto_02.jpg')[0]
im=Image.open(p).convert('RGB'); W,H=im.size
c=im.crop((int(W*.02),int(H*.02),int(W*.55),int(H*.58)))
s=max(c.size); o=Image.new('RGB',(s,s),'white'); o.paste(c,((s-c.width)//2,(s-c.height)//2)); o.save('ref_base_site.png'); print(W,H,o.size)
