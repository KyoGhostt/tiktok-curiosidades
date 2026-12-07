"""Voz (edge-tts, free) + legendas sincronizadas por palavra."""
import asyncio, edge_tts
from config import VOICE


async def _run(text, mp3, voice, rate="+8%"):
    com = edge_tts.Communicate(text, voice, rate=rate, boundary="WordBoundary")
    words = []
    with open(mp3, "wb") as f:
        async for ch in com.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                words.append((ch["offset"] / 1e7, (ch["offset"] + ch["duration"]) / 1e7, ch["text"]))
    return words


def limpar_texto(t):
    """Tira markdown/símbolos que a voz leria em voz alta ("asterisco") e que sujam a legenda."""
    import re
    t = re.sub(r"[*_#~`>|\\^]+", " ", t)          # *negrito*, _itálico_, # título, etc.
    import lang
    t = re.sub(r"\s*&\s*", lang.L["e"], t)
    t = re.sub(r"\s+", " ", t).strip()
    t = re.sub(lang.L["saudacao"], "", t, flags=re.I)  # nada de abrir com cumprimento
    return t[:1].upper() + t[1:]


def synth(text, mp3, voice=VOICE, rate="+8%"):
    return asyncio.run(_run(text, mp3, voice, rate))


def ajustar(mp3, words, alvo_s):
    """Acelera/desacelera levemente o áudio (sem mudar o tom) para durar exatamente alvo_s; reescala o tempo das palavras."""
    import subprocess, os
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp3)],
                             capture_output=True, text=True).stdout.strip() or 0)
    k = alvo_s / d if d else 1
    if not 0.85 <= k <= 1.15 or abs(k - 1) < 0.003:
        print(f"  áudio {d:.0f}s (alvo {alvo_s:.0f}s): sem ajuste", flush=True)
        return words
    tmp = str(mp3) + ".t.mp3"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp3), "-filter:a", f"atempo={1/k:.5f}", tmp], check=True)
    os.replace(tmp, str(mp3))
    print(f"  áudio {d:.1f}s -> {alvo_s:.1f}s (atempo {1/k:.3f})", flush=True)
    return [(a * k, b * k, t) for a, b, t in words]


def _ts(t):
    h, rem = divmod(t, 3600); m, s = divmod(rem, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def _clean(w):
    return w.strip().strip('"\'()[]{}«»“”').rstrip(".,;:").upper()


_FORTES_RAW = ("""cancer câncer morreu morte morrer matar mato matou mentira mentiu mentir traicao traição traiu trair traindo gravida grávida
processo processar polícia policia preso presa hospital doença doenca epilepsia segredo herança heranca divórcio divorcio
nunca jamais choque chocante louca louco furiosa furioso culpa culpada culpado odeio odeia ódio odio grito gritou socorro sangue
dinheiro demitido demitida expulsou expulsa amante vingança vinganca ameaçou ameaca enganou enganada enganado
cancer muerte murio murió mató mentira mintió traicion traición embarazada policía preso hospital enfermedad secreto herencia
divorcio nunca jamás locura culpa odio gritó sangre dinero despedido echó amante venganza amenazó engañó""").split()



def _norm(w):
    import unicodedata
    return "".join(ch for ch in unicodedata.normalize("NFD", w.lower()) if unicodedata.category(ch) != "Mn").strip(".,!?;:\"'()")

FORTES = {_norm(x) for x in _FORTES_RAW}


def make_ass(words, path, script=None, per=3, overlays=()):
    """Legenda estilo TikTok: grupos de até 3 palavras, palavra falada em amarelo."""
    toks = script.split() if script else []
    disp = toks if len(toks) == len(words) else [w[2] for w in words]
    head = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\n\n[V4+ Styles]\n"
            "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,"
            "Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n"
            "Style: Default,Montserrat ExtraBold,80,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,8,3,2,60,60,620,1\n"
            "Style: Badge,Montserrat ExtraBold,64,&H0000E5FF,&H0000E5FF,&H00000000,&H80000000,-1,0,0,0,100,100,2,0,1,6,2,8,60,60,230,1\n"
            "Style: End,Montserrat ExtraBold,58,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,6,2,8,60,60,1450,1\n\n"
            "[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n")
    # grupos: quebra em pontuação final/vírgula ou ao chegar em `per` palavras
    groups, cur = [], []
    for i, d in enumerate(disp):
        if cur and sum(len(_clean(disp[j])) + 1 for j in cur) + len(_clean(d)) > 15:
            groups.append(cur); cur = []
        cur.append(i)
        if len(cur) >= per or d.endswith((".", "?", "!", ",", ":", ";")):
            groups.append(cur); cur = []
    if cur: groups.append(cur)
    ev = []
    for gi, g in enumerate(groups):
        gend = words[groups[gi + 1][0]][0] if gi + 1 < len(groups) else words[g[-1]][1] + 0.3
        for k, wi in enumerate(g):
            st = words[wi][0]
            en = words[g[k + 1]][0] if k + 1 < len(g) else gend
            def _w(j):                                    # 07/12: palavras fortes em vermelho; falada em amarelo (forte: vermelho maior)
                c = _clean(disp[j]); forte = _norm(c) in FORTES
                if j == wi:
                    return ("{\\c&H003232FF&\\fscx122\\fscy122}" if forte else "{\\c&H0000E5FF&\\fscx112\\fscy112}") + c + "{\\r}"
                return ("{\\c&H003232FF&}" + c + "{\\r}") if forte else c
            txt = " ".join(_w(j) for j in g)
            ev.append(f"Dialogue: 0,{_ts(st)},{_ts(en)},Default,,0,0,0,,{txt}")
    end_t = words[-1][1] if words else 0
    for st, en, text, style in overlays:  # st/en: segundos; en=None => até o fim
        en = (end_t + 0.6) if en is None else en
        ev.append(f"Dialogue: 1,{_ts(max(st, 0))},{_ts(en)},{style},,0,0,0,,{text}")
    open(path, "w", encoding="utf-8").write(head + "\n".join(ev) + "\n")
    return end_t
