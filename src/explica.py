"""Teste 07/12: video explicativo ilustrado por IA (estilo 'como funciona', canal novo BR). Uso: explica.py "<tema>" [saida_dir]
Roteiro (LLM) -> imagens 3D-fofas (Pollinations, gratis) -> voz (edge-tts) -> zoom/pan por cena -> legenda palavra a palavra."""
import json, os, re, subprocess, sys, time, urllib.parse
from pathlib import Path
import requests
sys.path.insert(0, str(Path(__file__).parent))
import writer, tts

ESTILO = ("cute 3D render, low-poly toy-like miniature world, bright saturated colors, soft studio lighting, clean background, "
          "cross-section cutaway view when explaining insides, vertical 9:16 composition, no text, no letters, no watermark")
MASCOTE = "a small friendly yellow lightbulb character with big eyes, a tiny blue cap and a question mark on its glass"
SYSTEM = f"""Você escreve roteiros de vídeos curtos de TikTok que EXPLICAM como as coisas funcionam, em português do Brasil, tom curioso e leve.
Responda SÓ JSON: {{"titulo": "...", "cenas": [{{"texto": "...", "imagem": "...", "etiqueta": "..."}}]}}
Regras: 12 a 14 cenas. A 1ª cena é um gancho forte em 1 frase (pergunta ou fato surpreendente), sem cumprimento. Cada cena tem 1 a 2 frases curtas (15 a 25 palavras no total por cena),
linguagem simples, sem números complicados. Total de 230 a 290 palavras. Última cena: fecha com uma pergunta para comentários.
'imagem': prompt EM INGLÊS, descreve UMA cena visual concreta (objetos, onde está a câmera, corte transversal quando mostra por dentro). Em 2 ou 3 cenas inclua o mascote: {MASCOTE}.
Não escreva texto dentro da imagem. 'etiqueta': nome curto (1 a 3 palavras, português) de uma coisa que aparece, ou "" se não houver."""


def roteiro(tema):
    erros = []
    for name, url, key, model in writer.providers():
        for _ in range(2):
            try:
                d = writer._chat(url, key, model, SYSTEM, f"Tema: {tema}", tokens=4096)
                cs = [c for c in d.get("cenas", []) if c.get("texto") and c.get("imagem")]
                n = sum(len(c["texto"].split()) for c in cs)
                if len(cs) >= 8 and 150 <= n <= 360:
                    d["cenas"] = cs; return d
                erros.append(f"{name}: {len(cs)} cenas {n} palavras")
            except Exception as e:
                erros.append(f"{name}: {str(e)[:100]}"); time.sleep(5)
    raise RuntimeError("roteiro falhou: " + " | ".join(erros))


def imagem(prompt, out, seed):
    p = urllib.parse.quote(f"{prompt}. {ESTILO}")
    for k in range(5):
        try:
            r = requests.get(f"https://image.pollinations.ai/prompt/{p}", params={"width": 720, "height": 1280, "nologo": "true", "seed": seed + k, "model": "flux"}, timeout=120)
            if r.status_code == 200 and r.headers.get("content-type", "").startswith("image") and len(r.content) > 20000:
                Path(out).write_bytes(r.content); return True
            print("  img", r.status_code, len(r.content), flush=True)
        except Exception as e:
            print("  img erro", str(e)[:80], flush=True)
        time.sleep(6 * (k + 1))
    return False


def sh(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: raise RuntimeError(r.stderr[-600:])


def main(tema, d):
    d = Path(d); d.mkdir(parents=True, exist_ok=True)
    data = roteiro(tema); cs = data["cenas"]
    print("titulo:", data.get("titulo"), "| cenas:", len(cs), flush=True)
    (d / "roteiro.json").write_text(json.dumps(data, ensure_ascii=False, indent=2))
    texto = tts.limpar_texto(" ".join(c["texto"].strip() for c in cs)) + " Segue a conta pra aprender mais!"
    mp3 = d / "voz.mp3"
    words = tts.synth(texto, mp3, "pt-BR-AntonioNeural", rate="+10%")
    total = words[-1][1] + 0.6
    # limites das cenas pelo nº de palavras
    cont = [len(c["texto"].split()) for c in cs]; cont[-1] += 5
    tot_pal = sum(cont); nw = len(words); lim, acc = [0.0], 0
    for n in cont:
        acc += n; lim.append(words[min(nw - 1, round(acc / tot_pal * nw) - 1)][1] if acc < tot_pal else total)
    clips = []
    for i, c in enumerate(cs):
        img = d / f"img{i}.jpg"
        ok = imagem(c["imagem"], img, 100 + i * 7)
        if not ok and clips:
            img = d / f"img{i-1}.jpg"      # reaproveita a anterior se a IA falhar
        elif not ok:
            raise RuntimeError("sem imagem na cena 1")
        dur = max(1.2, lim[i + 1] - lim[i]); fr = int(dur * 30) + 2
        z = "min(zoom+0.0009,1.18)" if i % 2 == 0 else "if(eq(on,0),1.18,max(zoom-0.0009,1.0))"
        x = "iw/2-(iw/zoom/2)" if i % 3 else "(iw-iw/zoom)*on/%d" % fr
        clip = d / f"c{i}.mp4"
        sh(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", str(img), "-vf",
            f"scale=1296:2304:force_original_aspect_ratio=increase,crop=1296:2304,zoompan=z='{z}':x='{x}':y='ih/2-(ih/zoom/2)':d={fr}:s=1080x1920:fps=30,setsar=1",
            "-t", f"{dur:.2f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-pix_fmt", "yuv420p", str(clip)])
        clips.append(clip); time.sleep(2)
    lst = d / "lista.txt"; lst.write_text("".join(f"file '{c.name}'\n" for c in clips))
    ov = [(lim[i] + 0.2, lim[i] + 2.4, c["etiqueta"].upper(), "Badge") for i, c in enumerate(cs) if c.get("etiqueta")]
    ass = d / "leg.ass"; tts.make_ass(words, ass, script=texto, per=1, overlays=ov)
    mudo = d / "mudo.mp4"
    sh(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(mudo)])
    out = d / "video.mp4"
    sh(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mudo), "-i", str(mp3), "-vf", f"ass={ass}", "-map", "0:v", "-map", "1:a",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", str(out)])
    print(f"pronto: {out} {total:.0f}s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "output/explica")
