"""Estoque de vídeos. O manifesto (fila.json) fica no branch `estado`; os vídeos ficam no branch `media`
(links públicos e diretos, que o Buffer exige). O Buffer grátis guarda no máximo 10 posts agendados, então
o estoque espera aqui e vai sendo agendado conforme abre vaga, sempre na ordem das partes.
Comandos: add <pasta> | estoque | encher | limpar | pausar | retomar"""
import json, os, shutil, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
import buffer_post as bp
import schedule, lang

ESTADO = Path(os.environ.get("ESTADO_DIR", "/tmp/estado"))
MEDIA = Path(os.environ.get("MEDIA_DIR", "/tmp/media"))
REPO = os.environ.get("GITHUB_REPOSITORY", "KyoGhostt/tiktok-curiosidades")
RAW = f"https://raw.githubusercontent.com/{REPO}/" + ("media-es" if lang.CODE == "es" else "media") + ("" if lang.CODE == "pt" else f"/{lang.CODE}")
LIMITE = int(os.environ.get("LIMITE_BUFFER", "10"))   # o plano grátis aceita 10 agendados; o dia incompleto é completado nas próximas rodadas
FILA = ESTADO / "fila.json"

Q_POSTS = """query($o:OrganizationId!,$s:DateTime!){posts(first:100,input:{organizationId:$o,
  filter:{dueAt:{start:$s}},sort:[{field:dueAt,direction:asc}]}){edges{node{id status dueAt channelId}}}}"""


def load():
    return json.loads(FILA.read_text()) if FILA.exists() else {"stories": []}


def save(f):
    ESTADO.mkdir(parents=True, exist_ok=True)
    FILA.write_text(json.dumps(f, ensure_ascii=False, indent=1))


def partes(f):
    return [(s, p) for s in f["stories"] for p in s["partes"]]


def estoque(f):
    """Partes ainda não postadas (esperando ou já agendadas)."""
    return sum(1 for _, p in partes(f) if p["status"] in ("pendente", "agendado"))


def tg(msg):
    try:
        import telegram
        if telegram.configured():
            telegram.send_message(msg)
    except Exception as e:
        print("aviso telegram:", e)


def add(d):
    d = Path(d)
    info = json.loads((d / "info.json").read_text())
    dest = MEDIA / info["id"]
    dest.mkdir(parents=True, exist_ok=True)
    for p in info["partes"]:
        shutil.copy(d / p["arquivo"], dest / p["arquivo"])
    f = load()
    f["stories"].append({"id": info["id"], "titulo": info["titulo"], "n": info["n"], "origem": info["origem"], "tema": info.get("tema"), "sfx": info.get("sfx"),
                         "partes": [{"parte": p["parte"], "arquivo": p["arquivo"], "titulo": p["titulo"],
                                     "legenda": p["legenda"], "duracao_s": p["duracao_s"], "fundo": p.get("fundo"), "status": "pendente",
                                     "buffer_id": None, "due": None} for p in info["partes"]]})
    save(f)
    print(f"fila: +{info['titulo']} ({info['n']} partes); estoque={estoque(f)}")
    tg(f"📚 Nova história no estoque: {info['titulo']} ({info['n']} partes)")


def buffer_posts():
    org = bp.gql(bp.Q_ORG)["account"]["organizations"][0]["id"]
    ini = (datetime.now(timezone.utc) - timedelta(days=4)).strftime("%Y-%m-%dT%H:%M:%SZ")
    edges = bp.gql(Q_POSTS, {"o": org, "s": ini})["posts"]["edges"]
    ch = bp.tiktok_channel()    # o limite de 10 agendados é POR CANAL: só conta/olha os posts do canal deste idioma
    return org, {e["node"]["id"]: e["node"] for e in edges if e["node"].get("channelId") == ch}


def sync(f, posts):
    """Atualiza o status das partes agendadas conforme o Buffer (postado, erro, apagado)."""
    for _, p in partes(f):
        if p["status"] != "agendado" or not p["buffer_id"]:
            continue
        b = posts.get(p["buffer_id"])
        if b is None:
            p["status"] = "removido"      # apagado no Buffer: não reagenda sozinho
        elif b["status"] == "sent":
            p["status"] = "postado"
            p["postado_em"] = datetime.now(timezone.utc).isoformat()
        elif b["status"] == "error":
            p["status"] = "erro"


def encher():
    if not bp.key():
        print("sem BUFFER_API_KEY"); return
    f = load()
    if f.get("pausado"):
        print("fila pausada: não agenda (use 'retomar')"); return
    org, posts = buffer_posts()
    sync(f, posts)
    ativos = [b for b in posts.values() if b["status"] in ("scheduled", "sending")]
    agora = datetime.now(timezone.utc)
    ultimo = max([datetime.fromisoformat(b["dueAt"].replace("Z", "+00:00")) for b in ativos if b.get("dueAt")] + [agora])
    ch = bp.tiktok_channel()
    novos = []
    bloq = set(l.strip() for l in (Path(__file__).resolve().parent.parent / "bloqueadas.txt").read_text().split() ) if (Path(__file__).resolve().parent.parent / "bloqueadas.txt").exists() else set()
    pend = [(s, p) for s, p in partes(f) if p["status"] == "pendente" and s["id"] not in bloq]   # bloqueadas.txt: ids de histórias que NUNCA devem ser agendadas
    if pend and len(ativos) < LIMITE:
        slots = schedule.slots_after(max(ultimo, agora + timedelta(hours=1)), min(LIMITE - len(ativos), len(pend)))
        barradas = set()   # historias barradas pelo CEO nesta rodada: as partes seguintes nao podem ir sem a anterior
        for s_, p_ in pend:
            if len(novos) >= len(slots): break
            s, p, dt = s_, p_, slots[len(novos)]
            if s["id"] in barradas: continue
            if os.environ.get("CEO_GATE") == "1":   # CEO assiste o video antes de agendar (so o que ainda NAO foi agendado)
                vid = MEDIA / s["id"] / p["arquivo"]
                if vid.exists():
                    import ceo
                    rc, motivo = ceo.gate_video(str(vid), p["titulo"], p["legenda"], lang.L["canal"])
                    print(f"CEO gate '{p['titulo']}': codigo {rc} {motivo}", flush=True)
                    if rc == 5:
                        tg("⚠️ CEO indisponivel: nada agendado neste ciclo (" + motivo + "). Tenta de novo na proxima rodada."); break
                    if rc != 0:
                        for pp in s["partes"]:
                            if pp["status"] == "pendente": pp["status"] = "removido"; pp["ceo_motivo"] = motivo
                        barradas.add(s["id"])
                        tg(f"⛔ CEO barrou '{s['titulo']}' (historia inteira retirada da fila, nada foi postado dela): {motivo}")
                        continue
                else:
                    print("CEO gate: arquivo nao achado, pulando:", vid)
            url = f"{RAW}/{s['id']}/{p['arquivo']}"
            r = bp.gql(bp.M_POST, {"i": {
                "channelId": ch, "schedulingType": "automatic", "mode": "customScheduled",
                "dueAt": dt.isoformat(), "text": p["legenda"], "aiAssisted": True,
                "assets": [{"video": {"url": url, "metadata": {"thumbnailOffset": 1500}}}],
                "metadata": {"tiktok": {"isAiGenerated": True, "title": p["titulo"][:90]}}}})["createPost"]
            if r["__typename"] != "PostActionSuccess":
                msg = f"Buffer recusou '{p['titulo']}': {r.get('message')}"
                print(msg); tg("⚠️ " + msg); break
            p.update(status="agendado", buffer_id=r["post"]["id"], due=dt.isoformat())
            novos.append((p, dt))
            print(f"agendado: {p['titulo']} em {schedule.label(dt)}", flush=True)
    save(f)
    if novos:
        tg("✅ Agendado no TikTok:\n" + "\n".join(f"• {p['titulo']}: {schedule.label(dt)}" for p, dt in novos))
    print(f"buffer ativos={len(ativos)} novos={len(novos)} estoque={estoque(f)}")


def _registrar(s):
    """Guarda duracao/parte/tema de cada parte postada (o cerebro cruza com as metricas do Buffer pelo buffer_id)."""
    h = ESTADO / "historico.json"
    lst = json.loads(h.read_text()) if h.exists() else []
    ja = {x.get("buffer_id") for x in lst}
    for p in s["partes"]:
        if p.get("buffer_id") and p["buffer_id"] not in ja:
            lst.append({"buffer_id": p["buffer_id"], "duracao_s": p.get("duracao_s"), "parte": p["parte"], "n": len(s["partes"]),
                        "tema": s.get("tema"), "titulo": s["titulo"], "sfx": s.get("sfx"), "fundo": p.get("fundo")})
    h.write_text(json.dumps(lst[-600:], ensure_ascii=False))


def limpar():
    """Apaga do branch media as histórias totalmente postadas (ou removidas) há mais de 1 dia."""
    f = load()
    manter, apagadas = [], 0
    agora = datetime.now(timezone.utc)
    def velho(p):   # só apaga o vídeo 1 hora depois de postado (o Buffer pode ainda estar baixando o arquivo)
        t = p.get("postado_em")
        return p["status"] != "postado" or not t or agora - datetime.fromisoformat(t) > timedelta(hours=1)
    for s in f["stories"]:
        fim = all(p["status"] in ("postado", "erro", "removido") for p in s["partes"]) and all(velho(p) for p in s["partes"])
        if fim:
            _registrar(s)
            shutil.rmtree(MEDIA / s["id"], ignore_errors=True); apagadas += 1
        else:
            manter.append(s)
    f["stories"] = manter
    save(f)
    ids = {s["id"] for s in manter}
    if MEDIA.exists():
        for d in MEDIA.iterdir():
            if d.is_dir() and d.name not in (".git", "en", "es") and d.name not in ids:
                shutil.rmtree(d, ignore_errors=True); apagadas += 1
    print(f"limpar: removidas {apagadas} pasta(s) de video ja postado")


def pausa(valor):
    f = load(); f["pausado"] = valor; save(f)
    print("pausado =", valor)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "add": add(sys.argv[2])
    elif cmd == "estoque": print(estoque(load()))
    elif cmd == "encher": encher()
    elif cmd == "limpar": limpar()
    elif cmd == "pausar": pausa(True)
    elif cmd == "retomar": pausa(False)
    else: sys.exit("uso: fila.py add <pasta> | estoque | encher | limpar")
