"""gerar.py roteiro.json OUT  -> OUT/video.mp4 (voz edge-tts + frames Playwright + ffmpeg). Roda no Actions."""
import sys,os,json,asyncio,subprocess,glob,shutil
from multiprocessing import Pool
R=sys.argv[1]; OUT=sys.argv[2]; FPS=24; os.makedirs(OUT+"/fr",exist_ok=True); os.makedirs(OUT+"/au",exist_ok=True)
D=os.path.dirname(os.path.abspath(__file__)); r=json.load(open(R)); voz=r.get("voz","pt-BR-AntonioNeural")
def dur(f): return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]))
async def tts(i,txt):
    import edge_tts
    f=f"{OUT}/au/{i:02d}.mp3"; ev=[]
    try: c=edge_tts.Communicate(txt,voz,rate=r.get("rate","+0%"),boundary="WordBoundary")
    except TypeError: c=edge_tts.Communicate(txt,voz,rate=r.get("rate","+0%"))
    with open(f,"wb") as fh:
        async for ch in c.stream():
            if ch["type"]=="audio": fh.write(ch["data"])
            elif ch["type"]=="WordBoundary": ev.append((ch["offset"]/1e7,(ch["offset"]+ch["duration"])/1e7,ch["text"]))
    return f,ev
t=0.3; pal=[]; bt=[]; lst=[]
for i,b in enumerate(r["beats"]):
    f,ev=asyncio.run(tts(i,b["texto"])); d=dur(f); pad=0.28; ws=b["texto"].split()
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
        w=f.replace(".mp3",".wav"); subprocess.run(["ffmpeg","-v","error","-y","-i",f,"-ar","24000","-ac","1","-af","apad=pad_dur=0.28","-c:a","pcm_s16le",w])
        fh.write(f"file '{os.path.abspath(w)}'\n")
subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",f"{OUT}/au/l.txt","-c:a","pcm_s16le",f"{OUT}/voz.wav"],check=True)
tt=json.load(open(R)); 
for b,(a,c) in zip(tt["beats"],bt): b["t0"],b["t1"]=a,c
total=bt[-1][1]+0.6; spec=dict(beats=tt["beats"],palavras=pal,fim=total); json.dump(spec,open(OUT+"/spec.json","w"),ensure_ascii=False)
N=int(total*FPS); NP=int(os.environ.get("NP","4"))
def job(k):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        br=p.chromium.launch(); pg=br.new_page(viewport={"width":576,"height":1024}); pg.goto("file://"+D+"/motor.html"); pg.evaluate("window.SPEC="+json.dumps(spec,ensure_ascii=False))
        for n in range(k,N,NP):
            pg.evaluate(f"frame({n/FPS})"); pg.screenshot(path=f"{OUT}/fr/{n:05d}.jpg",type="jpeg",quality=92)
        br.close()
with Pool(NP) as P: P.map(job,range(NP))
subprocess.run(["ffmpeg","-v","error","-y","-framerate",str(FPS),"-i",f"{OUT}/fr/%05d.jpg","-i",f"{OUT}/voz.wav","-c:v","libx264","-pix_fmt","yuv420p","-crf","20","-c:a","aac","-b:a","160k","-shortest",f"{OUT}/video.mp4"],check=True)
print("OK",total,N)
