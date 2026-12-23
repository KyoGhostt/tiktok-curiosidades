"""montar_vaca.py CLIPES_DIR VOZ_DIR OUT.mp4 : junta c1..c6.mp4 + voz + musica + sfx + legenda palavra a palavra (ASS)."""
import sys, json, subprocess, os, numpy as np, wave
CL, VZ, OUT = sys.argv[1:4]; DUR = [4.4, 6.5, 6.8, 6.2, 6.6, 6.6]; SR = 24000; T = json.load(open(f"{VZ}/tempos.json"))
ini = [sum(DUR[:i]) for i in range(6)]; total = sum(DUR)
def run(*a): subprocess.run(list(a), check=True)
# --- voz
ins = []; fl = []
for i in range(6): ins += ["-i", f"{VZ}/{i:02d}.mp3"]; fl.append(f"[{i}:a]adelay={int((ini[i]+0.2)*1000)}|{int((ini[i]+0.2)*1000)},aresample={SR}[v{i}]")
run("ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fl) + ";" + "".join(f"[v{i}]" for i in range(6)) + "amix=inputs=6:normalize=0[a]", "-map", "[a]", "-t", str(total), "-ac", "1", "-c:a", "pcm_s16le", f"{OUT}.voz.wav")
# --- musica + sfx
L = int((total+1)*SR); mus = np.zeros(L, np.float32); sfx = np.zeros(L, np.float32); rng = np.random.default_rng(3)
def nota(f, t0, d, amp):
    i0 = int(t0*SR); n = min(int(d*SR), L-i0)
    if n <= 0: return
    x = np.arange(n)/SR; mus[i0:i0+n] += (amp*np.exp(-x*7)*np.minimum(1, x*200)*(np.sin(2*np.pi*f*x)+0.3*np.sin(4*np.pi*f*x))).astype(np.float32)
prog = [(261.6, 329.6, 392.0), (220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (196.0, 246.9, 392.0)]; bt = 60/112/2; k = 0; t = 0
while t < total+1:
    ch = prog[(k//8) % 4]; nota(ch[k % 3]*(2 if k % 2 else 1), t, 0.35, 0.12)
    if k % 8 == 0: nota(ch[0]/2, t, 1.2, 0.18)
    k += 1; t += bt
def whoosh(t0, d=0.3):
    i0 = int(t0*SR); n = min(int(d*SR), L-i0); x = rng.standard_normal(n).astype(np.float32); y = np.cumsum(x)*0.02; y -= np.convolve(y, np.ones(200)/200, "same"); sfx[i0:i0+n] += (y*np.sin(np.linspace(0, np.pi, n))**2*0.9).astype(np.float32)
def blip(t0, f=520):
    i0 = int(t0*SR); n = min(int(0.18*SR), L-i0); x = np.arange(n)/SR; sfx[i0:i0+n] += (0.5*np.sin(2*np.pi*(f+900*x)*x)*np.exp(-x*18)).astype(np.float32)
for s in ini[1:]: whoosh(s-0.1)
for i in range(4): blip(ini[3]+(20+i*30)/24, 440+i*110)
def wav(p, a):
    a = np.clip(a, -1, 1); w = wave.open(p, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a*32000).astype(np.int16).tobytes()); w.close()
wav(f"{OUT}.mus.wav", mus); wav(f"{OUT}.sfx.wav", sfx*0.6)
run("ffmpeg", "-v", "error", "-y", "-i", f"{OUT}.voz.wav", "-i", f"{OUT}.mus.wav", "-i", f"{OUT}.sfx.wav", "-filter_complex", "[0]volume=1.5[v];[1]volume=0.35[m];[2]volume=0.8[s];[v][m][s]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.95[a]", "-map", "[a]", "-c:a", "pcm_s16le", f"{OUT}.mix.wav")
# --- legenda ASS (grupos de 3 palavras, palavra atual em amarelo)
def ts(x): h = int(x//3600); m = int(x % 3600//60); s = x % 60; return f"{h}:{m:02d}:{s:05.2f}"
ev = []
for i, ln in enumerate(T):
    pw = [(a+ini[i]+0.2, b+ini[i]+0.2, w) for a, b, w in ln["palavras"]]
    for g in range(0, len(pw), 3):
        grp = pw[g:g+3]
        for j, (a, b, w) in enumerate(grp):
            fim = grp[j+1][0] if j+1 < len(grp) else b+0.15
            txt = " ".join(("{\\c&H00E6FF&}" + x[2].upper() + "{\\c&HFFFFFF&}") if q == j else x[2].upper() for q, x in enumerate(grp))
            ev.append(f"Dialogue: 0,{ts(a)},{ts(fim)},C,,0,0,0,,{txt}")
open(f"{OUT}.ass", "w").write("[Script Info]\nScriptType: v4.00+\nPlayResX: 720\nPlayResY: 1280\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\nStyle: C,DejaVu Sans,58,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,6,2,2,40,40,330,1\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n" + "\n".join(ev) + "\n")
# --- video
lst = f"{OUT}.lst"; open(lst, "w").write("".join(f"file '{os.path.abspath(CL)}/c{i}.mp4'\n" for i in range(1, 7)))
run("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", f"{OUT}.mix.wav", "-vf", f"scale=720:1280:flags=lanczos,subtitles={OUT}.ass", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", OUT)
print("OK", OUT)
