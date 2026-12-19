import os,sys,json,subprocess,base64,glob,re,urllib.request,time
contas=sys.argv[1].split(','); K=int(sys.argv[2]); out='/tmp/w'; os.makedirs(out,exist_ok=True); os.chdir(out)
def sh(c): return subprocess.run(c,shell=True,capture_output=True,text=True)
from faster_whisper import WhisperModel
import numpy as np
wm=WhisperModel("small",compute_type="int8")
KEYS=[k for k in (os.environ.get('GEMINI_API_KEY'),os.environ.get('GEMINI_API_KEY_2')) if k]
PROMPT="""Voce analisa um video curto vertical de TikTok (quadros em ordem + transcricao + metricas) para um estudio que quer REPLICAR a qualidade (nunca o conteudo/personagens) em animacao 3D no Blender. Responda em markdown CURTO (max 350 palavras), secoes:
**Formato/estrutura** (gancho, etapas, twist, CTA) | **Visual** (estilo 3D/2D, render, texturas, luz, personagens, cenarios) | **Camera e cortes** | **Efeitos/selos/legendas** | **Audio** (voz, musica, sfx) | **Notas 0-10** (visual, ritmo, roteiro, polimento) | **Copiar** (3 efeitos concretos) | **Como replicar no Blender/Python** (3 passos) | **Defeitos a evitar**."""
def gem(imgs,txt):
    parts=[{"type":"text","text":txt}]+[{"type":"image_url","image_url":{"url":"data:image/jpeg;base64,"+i}} for i in imgs]
    for model in ("gemini-2.5-flash","gemini-2.5-flash-lite"):
        for k in KEYS:
            try:
                b=json.dumps({"model":model,"max_tokens":1800,"messages":[{"role":"user","content":parts}]}).encode()
                r=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",b,{"Authorization":"Bearer "+k,"Content-Type":"application/json"})
                return json.load(urllib.request.urlopen(r,timeout=180))['choices'][0]['message']['content']
            except Exception as e: err=str(e); time.sleep(3)
    return "ERRO gemini: "+err
notas=[]
for c in contas:
    j=sh(f'yt-dlp -q --no-warnings -j --playlist-end 40 "https://www.tiktok.com/@{c}"').stdout.strip().split('\n')
    vs=[]
    for l in j:
        try: d=json.loads(l); vs.append(d)
        except: pass
    vs.sort(key=lambda d:-(d.get('view_count') or 0)); print(c,len(vs),'videos listados',flush=True)
    if not vs: notas.append(f"# @{c}\nNAO consegui listar (handle errado ou bloqueio).\n"); continue
    for d in vs[:K]:
        vid=d['id']; f=f"{c}_{vid}.mp4"
        r=sh(f'yt-dlp -q --no-warnings -o "{f}" "{d.get("webpage_url")}"')
        if not os.path.exists(f) or os.path.getsize(f)<50000: print('falhou',vid); continue
        dur=float(sh(f'ffprobe -v error -show_entries format=duration -of csv=p=0 {f}').stdout)
        cuts=sh(f"ffmpeg -i {f} -vf \"select='gt(scene,0.3)',showinfo\" -f null - 2>&1 | grep -c pts_time").stdout.strip()
        imgs=[]
        for i in range(14):
            t=dur*(i+.5)/14; sh(f'ffmpeg -v error -y -ss {t:.2f} -i {f} -frames:v 1 -vf scale=360:-1 -q:v 5 fr.jpg'); imgs.append(base64.b64encode(open('fr.jpg','rb').read()).decode())
        a=np.frombuffer(subprocess.check_output(["ffmpeg","-v","error","-i",f,"-f","f32le","-ac","1","-ar","16000","-"]),dtype=np.float32)
        seg,_=wm.transcribe(a); tr="\n".join(f"[{s.start:.0f}s] {s.text.strip()}" for s in seg)[:3500]
        met=f"conta @{c} | views {d.get('view_count')} | likes {d.get('like_count')} | duracao {dur:.0f}s | cortes detectados {cuts} (~{int(cuts)/dur*60:.0f}/min) | titulo: {d.get('title','')[:120]}"
        n=gem(imgs,PROMPT+"\n\nMETRICAS: "+met+"\n\nTRANSCRICAO:\n"+tr)
        notas.append(f"## @{c} — {vid}\n{met}\n\n{n}\n"); print('ok',vid,flush=True)
        open('notas.md','w').write("\n".join(notas)); os.remove(f)
open('notas.md','w').write("\n".join(notas))
