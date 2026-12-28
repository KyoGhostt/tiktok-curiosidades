import json,subprocess,sys,re
from PIL import Image
rot,out=sys.argv[1],sys.argv[2]
r=json.load(open(rot)); v=out+'/video.mp4'
def sh(c): return subprocess.run(c,shell=True,capture_output=True,text=True)
p=json.loads(sh(f'ffprobe -v error -show_streams -show_format -of json {v}').stdout)
dur=float(p['format']['duration']); st=p['streams']
vs=[s for s in st if s['codec_type']=='video'][0]; au=[s for s in st if s['codec_type']=='audio']
vol=sh(f'ffmpeg -i {v} -af volumedetect -f null - 2>&1').stdout
m=re.search(r'mean_volume: (-?[\d.]+)',vol); mv=float(m.group(1)) if m else -99
bad=0
for i in range(12):
    t=dur*(i+.5)/12; sh(f'ffmpeg -v error -y -ss {t} -i {v} -frames:v 1 /tmp/qa.png')
    im=Image.open('/tmp/qa.png').convert('L'); px=list(im.resize((64,64)).getdata())
    mu=sum(px)/len(px); sd=(sum((x-mu)**2 for x in px)/len(px))**.5
    if sd<12: bad+=1
chk={'duracao_60_120':60<=dur<=120,'resolucao':(vs['width'],vs['height'])==(576,1024),'tem_audio':bool(au),'volume_ok':-30<mv<-8,'sem_quadro_vazio':bad==0}
t=r['titulo']; base=re.sub(r'\s*\(Parte.*\)','',t); parte=re.search(r'Parte (\d+)',t)
n=int(parte.group(1)) if parte else 1
import os
if os.environ.get('TOTAL_PARTES')=='1': cap=f"{base}. Qual final você esperava? Comenta e segue o Zeca! #nessacidade #historia #animacao #plottwist #fyp"
elif os.environ.get('ULTIMA')=='1': cap=f"{base}. Parte {n} (final). Qual história você quer ver agora? Comenta e segue o Zeca! #nessacidade #historia #animação #curiosidades #fyp"
else: cap=f"{base}. Parte {n}. Quer a Parte {n+1}? Comenta SIM e segue o Zeca! #nessacidade #historia #animação #curiosidades #fyp"
res={'qa_ok':all(chk.values()),'checks':chk,'duracao':round(dur,1),'volume_medio_db':mv,'legenda':cap,'POSTAR':'so apos aprovacao do dono'}
json.dump(res,open(out+'/post.json','w'),ensure_ascii=False,indent=1); print(json.dumps(res,ensure_ascii=False,indent=1))
