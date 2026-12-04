# pes dourados (previas) a partir da 96094, com o mesmo script da troca de cor da base do app. Local, sem credito.
import glob,os,subprocess
APP='C:/Users/USER/Desktop/Projeto/Kit-Ferramenta-Marketing-Drossi/correcao-fotos-antigas'
D=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/96094 *')[0]+'/_novas/'
AQ=APP+'/receitas/base-dourada_pu_96036/previas/'
REC=glob.glob(os.path.expanduser('~/Downloads/d*Studio_files/recolor-estofado'))[0]
for t in ('frente45','costas45'):
    for c in ['Bege','Whisky','Camel','Nozes','Branco','Preto','Verde']:
        a=D+f'{c}_{t}_pe-ferro_v1.jpg';s=AQ+f'{c}_{t}.jpg'
        r=subprocess.run([REC+'/.venv/Scripts/python.exe',APP+'/trocar_cor_base_2x.py','--mestre',a,'--ref-base',APP+'/data/banco_bases/metalica__dourado_v1.png','--entradas',a,'--saidas',s],cwd=REC,capture_output=True,text=True,encoding='utf-8',env={**os.environ,'PYTHONIOENCODING':'utf-8'})
        print(c,t,(r.stdout or r.stderr).strip().splitlines()[-1][:200])
