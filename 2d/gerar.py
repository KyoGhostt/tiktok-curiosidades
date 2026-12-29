"""gerar.py roteiro.json OUT  -> OUT/video.mp4 (voz edge-tts + frames Playwright + ffmpeg). Roda no Actions."""
import sys,os,json,asyncio,subprocess,glob,shutil
R=sys.argv[1]; OUT=sys.argv[2]; FPS=24; os.makedirs(OUT+"/fr",exist_ok=True); os.makedirs(OUT+"/au",exist_ok=True)
D=os.path.dirname(os.path.abspath(__file__)); r=json.load(open(R)); voz=r.get("voz","pt-BR-AntonioNeural")
def dur(f): return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]))
async def tts(i,txt):
    import edge_tts, time
    f=f"{OUT}/au/{i:02d}.mp3"; ult=None
    for t_ in range(3):   # o edge-tts as vezes bloqueia o IP do runner: tenta de novo com espera
        ev=[]
        try:
            try: c=edge_tts.Communicate(txt,voz,rate=r.get("rate","+14%"),boundary="WordBoundary")
            except TypeError: c=edge_tts.Communicate(txt,voz,rate=r.get("rate","+14%"))
            with open(f,"wb") as fh:
                async for ch in c.stream():
                    if ch["type"]=="audio": fh.write(ch["data"])
                    elif ch["type"]=="WordBoundary": ev.append((ch["offset"]/1e7,(ch["offset"]+ch["duration"])/1e7,ch["text"]))
            return f,ev
        except Exception as e:
            ult=e; print("edge-tts falhou",t_+1,str(e)[:90],flush=True); await asyncio.sleep(4*(t_+1))
    try:   # plano B: gTTS (Google); sem tempos por palavra, o codigo abaixo distribui pelo tamanho das palavras
        from gtts import gTTS
        gTTS(txt,lang="pt",tld="com.br").save(f); print("voz: gTTS (plano B)",flush=True)
        return f,[]
    except Exception as e2:
        raise RuntimeError(f"edge-tts: {ult}; gTTS: {e2}")
t=0.3; pal=[]; bt=[]; lst=[]
for i,b in enumerate(r["beats"]):
    f,ev=asyncio.run(tts(i,b["texto"])); d=dur(f); pad=0.12; ws=b["texto"].split()
    if len(ev)!=len(ws): # fallback: proporcional aos caracteres
        tot=sum(len(w) for w in ws); acc=0; ev=[]
        for w in ws: ev.append((acc/tot*d,(acc+len(w))/tot*d,w)); acc+=len(w)
    for (a,c,_),w in zip(ev,ws): pal.append(dict(w=w,t0=t+a,t1=t+c))
    bt.append([t,t+d+pad]); lst.append((f,t,d+pad)); t+=d+pad
bt[0][0]=0
# audio: concatena com silencio entre beats
sil=f"{OUT}/au/sil.wav"; subprocess.run(["ffmpeg","-v","error","-y","-f","lavfi","-i","anullsrc=r=24000:cl=mono","-t","0.3","-c:a","pcm_s16le",sil])
with open(f"{OUT}/au/l.txt","w") as fh:
    fh.write(f"file '{os.path.abspath(sil)}'\n")
    for f,_,dd in lst:
        w=f.replace(".mp3",".wav"); subprocess.run(["ffmpeg","-v","error","-y","-i",f,"-ar","24000","-ac","1","-af","apad=pad_dur=0.12","-c:a","pcm_s16le",w])
        fh.write(f"file '{os.path.abspath(w)}'\n")
subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",f"{OUT}/au/l.txt","-c:a","pcm_s16le",f"{OUT}/voz.wav"],check=True)
tt=json.load(open(R)); tt_=tt
for b,(a,c) in zip(tt["beats"],bt): b["t0"],b["t1"]=a,c
total=bt[-1][1]+0.6; spec=dict(beats=tt["beats"],palavras=pal,fim=total); json.dump(spec,open(OUT+"/spec.json","w"),ensure_ascii=False)

# ---- musica procedural + sfx
import numpy as np,wave
SR=24000; L=int((total+1)*SR); mus=np.zeros(L,np.float32); sfx=np.zeros(L,np.float32)
def nota(f,t0,d,amp):
    i0=int(t0*SR); n=int(d*SR); 
    if i0>=L: return
    n=min(n,L-i0); x=np.arange(n)/SR; e=np.exp(-x*7)*np.minimum(1,x*200)
    mus[i0:i0+n]+=(amp*e*(np.sin(2*np.pi*f*x)+0.3*np.sin(4*np.pi*f*x))).astype(np.float32)
prog=[(261.6,329.6,392.0),(220.0,261.6,329.6),(174.6,220.0,261.6),(196.0,246.9,392.0)]; bpm=112; bt=60/bpm/2; k=0; tt=0
while tt<total+1:
    ch=prog[(k//8)%4]; nota(ch[k%3]*(2 if k%2 else 1),tt,0.35,0.16); 
    if k%8==0: nota(ch[0]/2,tt,1.2,0.22)
    k+=1; tt+=bt
rng=np.random.default_rng(3)
def whoosh(t0,d=0.28):
    i0=int(t0*SR); n=int(d*SR); n=min(n,L-i0)
    if n<=0: return
    x=rng.standard_normal(n).astype(np.float32); env=np.sin(np.linspace(0,np.pi,n))**2
    y=np.cumsum(x)*0.02; y-=np.convolve(y,np.ones(200)/200,"same"); sfx[i0:i0+n]+=(y*env*0.9).astype(np.float32)
def blip(t0,f=520):
    i0=int(t0*SR); n=min(int(0.16*SR),L-i0)
    if n<=0: return
    x=np.arange(n)/SR; sfx[i0:i0+n]+=(0.5*np.sin(2*np.pi*(f+900*x)*x)*np.exp(-x*20)).astype(np.float32)
for b in tt_["beats"][1:]: whoosh(b["t0"]-0.06)
for b in tt_["beats"]:
    for f in b.get("fx",[]):
        if f.get("k") in ("pop","pilula","placa"): blip(b["t0"]+f.get("t",0))
def wav(p,a):
    a=np.clip(a,-1,1); w=wave.open(p,"wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a*32000).astype(np.int16).tobytes()); w.close()
wav(OUT+"/mus.wav",mus*0.5); wav(OUT+"/sfx.wav",sfx*0.6)
subprocess.run(["ffmpeg","-v","error","-y","-i",OUT+"/voz.wav","-i",OUT+"/mus.wav","-i",OUT+"/sfx.wav","-filter_complex","[0][1][2]amix=inputs=3:duration=first:normalize=0:weights=1 0.35 0.7[a]","-map","[a]","-c:a","pcm_s16le",OUT+"/mix.wav"],check=True)
N=int(total*FPS); NP=int(os.environ.get("NP","4"))
ps=[subprocess.Popen([sys.executable,D+"/quadros.py",OUT,str(k),str(NP),str(FPS),str(N)]) for k in range(NP)]
assert all(p.wait()==0 for p in ps),"falha ao renderizar quadros"
subprocess.run(["ffmpeg","-v","error","-y","-framerate",str(FPS),"-i",f"{OUT}/fr/%05d.jpg","-i",f"{OUT}/mix.wav","-c:v","libx264","-pix_fmt","yuv420p","-crf","20","-c:a","aac","-b:a","160k","-shortest",f"{OUT}/video.mp4"],check=True)
print("OK",total,N)
