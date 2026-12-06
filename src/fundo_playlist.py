"""Baixa os N primeiros videos de uma playlist do YouTube como fundo (ex.: slime ASMR), padroniza 1080x1920 sem audio (recorte central
se for horizontal) e guarda no release "fundos" com prefixo <jogo>_. Gera quadros de conferencia em /tmp/previews.
Uso: fundo_playlist.py <url_playlist> <jogo> [n=3]   (usa o secret YT_COOKIES se existir)"""
import os, sys, subprocess
from pathlib import Path
import biblioteca as b

url, jogo = sys.argv[1], sys.argv[2]
n = int(sys.argv[3]) if len(sys.argv) > 3 else 3
ck = os.environ.get("YT_COOKIES", "").strip()
cookies = []
if ck:
    (b.W / "cookies.txt").write_text(ck + "\n"); cookies = ["--cookies", str(b.W / "cookies.txt")]
else:
    print("AVISO: secret YT_COOKIES vazio; o YouTube pode bloquear")
r = b.sh(["yt-dlp", "--no-warnings", "--flat-playlist", "--playlist-end", str(n), "--print", "%(id)s|%(duration)s|%(title)s", *cookies, url])
print(r.stdout[-1500:], r.stderr[-300:])
ids = [l.split("|")[0] for l in r.stdout.splitlines() if l.strip()][:n]
for vid in ids:
    nome = f"{jogo}_{vid}.mp4"
    for f in b.W.glob("raw.*"): f.unlink()
    raw = []
    for cli in ("default", "tv", "tv_embedded", "mweb", "android_vr", "web_safari", "ios"):
        ex = [] if cli == "default" else ["--extractor-args", f"youtube:player_client={cli}"]
        d = b.sh(["yt-dlp", "--no-warnings", "--no-playlist", *cookies, *ex, "-f", "bv*[height<=1080]+ba/bv*[height<=1080]/b",
                  "--download-sections", f"*0-{b.MAX_S + 60}", "-o", str(b.W / "raw.%(ext)s"), f"https://www.youtube.com/watch?v={vid}"])
        raw = list(b.W.glob("raw.*"))
        print(f"  cliente {cli}: {'OK' if raw and not d.returncode else 'falhou ' + (d.stderr or d.stdout).strip()[-120:]}")
        if raw and not d.returncode: break
    if not raw:
        print(f"FALHOU {nome}"); continue
    b.processar(raw[0], nome, forcar=True)
