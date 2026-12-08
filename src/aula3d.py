"""Aula 3D v1 (08/12): voz + legenda + render Blender -> video.mp4. Uso: aula3d.py <saida_dir>"""
import json, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import tts

FRASES = [
    "Você sabia que a sua casa pode estar em cima de terra mole?",
    "Os primeiros metros do chão são fofos, como uma esponja.",
    "Se a casa ficar só em cima disso, ela afunda aos poucos.",
    "Por isso os engenheiros enterram estacas.",
    "Elas descem até a terra firme, lá no fundo.",
    "Aí a casa fica de pé por muitos anos! E você, já viu uma estaca? Comenta aí! Segue a conta pra aprender mais!",
]
ROTULOS = [(1, 0.7, "TERRA FOFA"), (3, 0.6, "ESTACA"), (4, 0.6, "TERRA FIRME")]


def main(d):
    d = Path(d); d.mkdir(parents=True, exist_ok=True)
    texto = " ".join(FRASES); mp3 = d / "voz.mp3"
    words = tts.synth(texto, mp3, "pt-BR-AntonioNeural", rate="+8%")
    total = words[-1][1] + 0.7
    cont = [len(f.split()) for f in FRASES]; tot = sum(cont); nw = len(words); lim, acc = [0.0], 0
    for n in cont:
        acc += n; lim.append(words[min(nw - 1, round(acc / tot * nw) - 1)][1] if acc < tot else total)
    beats = [[round(lim[i], 2), round(lim[i + 1], 2)] for i in range(len(FRASES))]
    (d / "plan.json").write_text(json.dumps({"fps": 24, "beats": beats}))
    print("beats:", beats, flush=True)
    ov = [(beats[i][0] + off, beats[i][0] + off + 2.2, t, "Rotulo") for i, off, t in ROTULOS]
    ass = d / "leg.ass"; tts.make_ass(words, ass, script=texto, per=1, overlays=ov)
    s = ass.read_text()
    s = s.replace("Style: Badge,", "Style: Rotulo,Montserrat ExtraBold,46,&H00202020,&H00202020,&H00FFFFFF,&H00FFFFFF,-1,0,0,0,100,100,0,0,3,10,0,5,60,60,520,1\nStyle: Badge,")
    ass.write_text(s)
    fr = d / "frames"
    subprocess.run(["xvfb-run", "-a", "-s", "-screen 0 1280x1024x24", "blender", "-b", "-P", "blender/aula.py", "--", str(d / "plan.json"), str(fr)], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "24", "-i", str(fr / "f_%04d.png"), "-i", str(mp3), "-vf", f"scale=1080:1920:flags=lanczos,ass={ass}",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", str(d / "video.mp4")], check=True)
    print(f"pronto {total:.0f}s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "output/aula3d")
