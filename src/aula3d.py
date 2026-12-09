"""Aula 3D v3: roteiro JSON -> voz + legenda + render Blender (engine.py) -> video.mp4. Uso: aula3d.py <roteiro.json> <saida_dir>"""
import json, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import tts


def main(rot, d):
    r = json.loads(Path(rot).read_text()); d = Path(d); d.mkdir(parents=True, exist_ok=True); B = r["beats"]
    FRASES = [b["frase"] for b in B]; texto = " ".join(FRASES); mp3 = d / "voz.mp3"
    words = tts.synth(texto, mp3, r.get("voz", "pt-BR-AntonioNeural"), rate="+8%")
    total = words[-1][1] + 0.7
    cont = [len(f.split()) for f in FRASES]; tot = sum(cont); nw = len(words); lim, acc = [0.0], 0
    for n in cont:
        acc += n; lim.append(words[min(nw - 1, round(acc / tot * nw) - 1)][1] if acc < tot else total)
    beats = [[round(lim[i], 2), round(lim[i + 1], 2)] for i in range(len(FRASES))]
    (d / "plan.json").write_text(json.dumps({"fps": 24, "beats": beats}))
    (d / "story.json").write_text(json.dumps({"base": r.get("base", "campo"), "beats": B}))
    ov = [(beats[i][0] + 0.5, beats[i][0] + 3.2, b["rotulo"], "Rotulo") for i, b in enumerate(B) if b.get("rotulo")]
    ass = d / "leg.ass"; tts.make_ass(words, ass, script=texto, per=1, overlays=ov)
    s = ass.read_text()
    s = s.replace("Style: Badge,", "Style: Rotulo,Montserrat ExtraBold,40,&H00202020,&H00202020,&H00FFFFFF,&H00FFFFFF,-1,0,0,0,100,100,0,0,3,10,0,8,60,60,300,1\nStyle: Badge,")
    ass.write_text(s)
    fr = d / "frames"
    subprocess.run(["xvfb-run", "-a", "-s", "-screen 0 1280x1024x24", "blender", "-b", "-P", "blender/engine.py", "--", str(d / "plan.json"), str(d / "story.json"), str(fr)], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "24", "-i", str(fr / "f_%04d.png"), "-i", str(mp3), "-vf", f"scale=1080:1920:flags=lanczos,ass={ass}",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", str(d / "video.mp4")], check=True)
    print(f"pronto {total:.0f}s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "output/aula3d")
