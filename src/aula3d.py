import os
"""Aula 3D v3: roteiro JSON -> voz + legenda + render Blender (engine.py) -> video.mp4. Uso: aula3d.py <roteiro.json> <saida_dir>"""
import json, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import tts


def sfx(d, voz, beats, B, total):
    """voz + pops (props surgindo) + whoosh nos cortes + musica leve. Tudo sintetizado no ffmpeg."""
    def gen(nome, expr):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", expr, str(d / nome)], check=True)
    gen("rew.wav", "aevalsrc='sin(2*PI*(1800-1500*t)*t)*0.4*(0.6+0.4*sin(2*PI*30*t)):d=0.9:s=44100'")
    gen("pop.wav", "aevalsrc='sin(2*PI*(350+1100*t)*t)*exp(-14*t)*0.9:d=0.3:s=44100'")
    gen("whoosh.wav", "anoisesrc=d=0.45:c=pink:a=0.5,highpass=f=500,lowpass=f=5000,afade=t=in:d=0.2,afade=t=out:st=0.2:d=0.25")
    gen("musica.wav", f"aevalsrc='0.12*(sin(2*PI*220*t)*(0.5+0.5*sin(2*PI*0.25*t))+sin(2*PI*277.18*t)*(0.5+0.5*sin(2*PI*0.2*t))+sin(2*PI*329.63*t)*(0.5+0.5*sin(2*PI*0.15*t)))*0.5:d={total + 1:.1f}:s=44100'")
    ev = []   # (t, arquivo, vol)
    for i, b in enumerate(B):
        if i: ev.append((beats[i][0], "rew.wav" if b.get("rebobina") else "whoosh.wav", 0.6 if b.get("rebobina") else 0.5))
        for k, _ in enumerate(b.get("props", [])[:6]): ev.append((beats[i][0] + 0.12 * k, "pop.wav", 0.55))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(voz), "-i", str(d / "musica.wav")]
    for _, a, _v in ev: cmd += ["-i", str(d / a)]
    fc = ["[0]volume=1.0[v]", "[1]volume=0.35[m]"]; lab = ["[v]", "[m]"]
    for j, (t, a, vol) in enumerate(ev):
        ms = int(t * 1000); fc.append(f"[{j + 2}]adelay={ms}|{ms},volume={vol}[e{j}]"); lab.append(f"[e{j}]")
    fc.append("".join(lab) + f"amix=inputs={len(lab)}:normalize=0:duration=first,alimiter=limit=0.95[out]")
    out = d / "mix.m4a"
    subprocess.run(cmd + ["-filter_complex", ";".join(fc), "-map", "[out]", "-c:a", "aac", str(out)], check=True)
    return out


def main(rot, d, modo="tudo"):
    r = json.loads(Path(rot).read_text()); d = Path(d); d.mkdir(parents=True, exist_ok=True); B = r["beats"]
    FRASES = [b["frase"] for b in B]; texto = " ".join(FRASES); mp3 = d / "voz.mp3"
    elenco = r.get("elenco") or {}
    if elenco and any(b.get("quem") for b in B):   # historia: uma voz por personagem, beat a beat
        words, beats, t0, partes = [], [], 0.0, []
        for i, b in enumerate(B):
            voz = (elenco.get(b.get("quem")) or {}).get("voz", r.get("voz", "pt-BR-AntonioNeural")); pi = d / f"p{i}.mp3"
            w = tts.synth(b["frase"], pi, voz, rate=b.get("rate", "+5%")); dur = w[-1][1] + 0.35
            pp = d / f"p{i}p.mp3"; subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(pi), "-af", f"apad=whole_dur={dur:.3f}", "-t", f"{dur:.3f}", "-ar", "24000", str(pp)], check=True); pi = pp
            words += [(a + t0, e + t0, x) for a, e, x in w]; beats.append([round(t0, 2), round(t0 + dur, 2)]); partes.append(pi); t0 += dur
        total = t0
        lst = d / "lista.txt"; lst.write_text("".join(f"file '{p.resolve()}'\n" for p in partes))
        # cada trecho tem silencio de 0.35 s no fim: usa apad pra casar com a duracao do beat
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c:a", "libmp3lame", "-q:a", "3", str(mp3)], check=True)
        beats[-1][1] = round(total + 0.4, 2)
    else:
        words = tts.synth(texto, mp3, r.get("voz", "pt-BR-AntonioNeural"), rate="+8%")
        total = words[-1][1] + 0.7
        cont = [len(f.split()) for f in FRASES]; tot = sum(cont); nw = len(words); lim, acc = [0.0], 0
        for n in cont:
            acc += n; lim.append(words[min(nw - 1, round(acc / tot * nw) - 1)][1] if acc < tot else total)
        beats = [[round(lim[i], 2), round(lim[i + 1], 2)] for i in range(len(FRASES))]
    (d / "plan.json").write_text(json.dumps({"fps": 24, "beats": beats}))
    (d / "story.json").write_text(json.dumps({"base": r.get("base", "campo"), "elenco": elenco, "beats": B}))
    ov = [(beats[i][0] + 0.5, beats[i][0] + 3.2, b["rotulo"], "Rotulo") for i, b in enumerate(B) if b.get("rotulo")]
    rew = []
    for i, b in enumerate(B):   # selos: mau=vermelho, bom=verde, peca=amarelo (como nos canais de referencia)
        _liv = {"vale", "faixas", "ponte_viga", "ponte_arco", "ponte_suspensa", "trelica", "cano", "seta", "rio", "estrada", "lote", "terra", "bueiro", "canoL", "piscina", "buraco", "confete", "chuva"}
        _anc = os.environ.get("ANCORAR", "1") == "1" and any(p["tipo"] not in _liv and len(p.get("pos", [])) >= 2 for p in b.get("props", []))
        for k, (txt, tp) in enumerate(b.get("selos", [])[:3]):
            if _anc and k < 2: continue   # os 2 primeiros selos agora ficam presos ao objeto (blender/engine.py)
            a0 = beats[i][0] + 0.6 + 1.6 * k; ov.append((a0, min(beats[i][1], a0 + 3.4), ("✖ " if tp == "mau" else "✔ " if tp == "bom" else "● ") + txt, {"mau": "SeloMau", "bom": "SeloBom"}.get(tp, "SeloPeca")))
        if b.get("rebobina"): rew.append(round(beats[i][0], 2)); ov.append((beats[i][0], beats[i][0] + 0.9, "◀◀ REBOBINANDO", "SeloMau"))
    ass = d / "leg.ass"; tts.make_ass(words, ass, script=texto, per=1, overlays=ov)
    s = ass.read_text()
    est = "".join(f"Style: {n},Montserrat ExtraBold,64,{c},{k},{k},{k},-1,0,0,0,100,100,0,0,3,9,0,8,60,60,{mv},1\n" for n, c, k, mv in (("SeloMau", "&H00FFFFFF", "&H003539E5", 330), ("SeloBom", "&H00FFFFFF", "&H004F9E2E", 330), ("SeloPeca", "&H00202020", "&H0000B8F5", 330)))
    s = s.replace("Style: Badge,", est + "Style: Badge,", 1)
    s = s.replace("Style: Badge,", "Style: Rotulo,Montserrat ExtraBold,80,&H00202020,&H00202020,&H00FFFFFF,&H00FFFFFF,-1,0,0,0,100,100,0,0,3,10,0,8,60,60,260,1\nStyle: Badge,")
    ass.write_text(s)
    fr = d / "frames"; mix = sfx(d, mp3, beats, B, total)
    (d / "meta.json").write_text(json.dumps({"total": total, "rew": rew}))
    if modo == "prep": print(f"prep ok {total:.0f}s", flush=True); return
    if modo == "tudo":
        subprocess.run(["xvfb-run", "-a", "-s", "-screen 0 1280x1024x24", "blender", "-b", "-P", "blender/engine.py", "--", str(d / "plan.json"), str(d / "story.json"), str(fr)], check=True)
    encode(d, fr, mix, ass)
    print(f"pronto {total:.0f}s", flush=True)


def grafo(rew, ass, pre="scale=1080:1920:flags=lanczos"):
    """filter_complex: em cada 'rebobina' os 0,8 s finais da cena anterior tocam de tras pra frente com visual de fita (sepia, ruido, tremida)."""
    look = "colorchannelmixer=.393:.769:.189:0:.349:.686:.168:0:.272:.534:.131,noise=alls=22:allf=t,rgbashift=rh=-6:bh=6,eq=contrast=1.08"
    g = f"[0:v]{pre},format=rgb24[v0]"; n = 0
    for t in rew:
        if t < 1.0: continue
        g += f";[v{n}]split=2[a{n}][b{n}];[b{n}]trim=start={t - 0.8:.2f}:end={t:.2f},setpts=PTS-STARTPTS,reverse,setpts=PTS+{t:.2f}/TB,{look}[r{n}];[a{n}][r{n}]overlay=enable='between(t,{t:.2f},{t + 0.8:.2f})':eof_action=pass[v{n + 1}]"; n += 1
    return g + f";[v{n}]ass={ass},format=yuv420p[vout]"


def encode(d, fr, mix, ass):
    rew = json.loads((d / "meta.json").read_text()).get("rew", []) if (d / "meta.json").exists() else []
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "24", "-i", str(fr / "f_%04d.png"), "-i", str(mix), "-filter_complex", grafo(rew, ass), "-map", "[vout]", "-map", "1:a",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(d / "video.mp4")], check=True)


if __name__ == "__main__":
    a = sys.argv
    if len(a) > 3 and a[3] == "final":
        d = Path(a[2]); encode(d, d / "frames", d / "mix.m4a", d / "leg.ass"); print("pronto", flush=True)
    else:
        main(a[1], a[2] if len(a) > 2 else "output/aula3d", a[3] if len(a) > 3 else "tudo")
