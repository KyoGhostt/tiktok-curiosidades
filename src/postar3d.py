"""Posta um video 3D (release teste-aula-*) no TikTok do canal 3D via Buffer. ISOLADO dos canais PT/ES.
Padrao = SIMULACAO (nao posta). So posta com POSTAR=1.
Env: BUFFER_API_KEY, GH_TOKEN; canal = CANAL3D_ID (opcional) ou o canal TikTok 'nessacidade.zeca' achado pelo nome.
Uso: postar3d.py <video.mp4> "<titulo>" "<legenda>" [slug]
"""
import os, subprocess, sys, time, json, re
from datetime import datetime, timedelta, timezone
from pathlib import Path
import requests

REPO = os.environ.get("GITHUB_REPOSITORY", "KyoGhostt/tiktok-curiosidades")
BRANCH = "media-3d"
SLOTS = [(12, 0), (17, 0), (20, 0)]   # horario de Brasilia (UTC-3)
API = "https://api.buffer.com"
M_POST = """mutation($i:CreatePostInput!){createPost(input:$i){__typename ... on PostActionSuccess{post{id status dueAt}} ... on MutationError{message}}}"""
Q_POSTS = "query($c:ChannelId!){posts(first:100,input:{channelIds:[$c],sort:[{field:dueAt,direction:desc}]}){edges{node{dueAt status}}}}"


def gql(q, v=None):
    r = requests.post(API, json={"query": q, "variables": v or {}}, timeout=60, headers={"Authorization": f"Bearer {os.environ['BUFFER_API_KEY'].strip()}"})
    r.raise_for_status(); j = r.json()
    if j.get("errors"): raise RuntimeError(str(j["errors"])[:400])
    return j["data"]


def proximo_slot(minimo):
    br = timezone(timedelta(hours=-3)); t = minimo.astimezone(br)
    for dia in range(0, 14):
        for h, m in SLOTS:
            c = (t + timedelta(days=dia)).replace(hour=h, minute=m, second=0, microsecond=0)
            if c > t: return c
    return t + timedelta(days=1)


def publicar_media(video, slug):
    """Coloca o mp4 no branch media-3d (publico) e devolve a URL raw que o Buffer baixa."""
    wd = Path("/tmp/m3d"); subprocess.run(["rm", "-rf", str(wd)])
    url = f"https://x-access-token:{os.environ['GH_TOKEN']}@github.com/{REPO}.git"
    if subprocess.run(["git", "clone", "-q", "--depth", "1", "-b", BRANCH, url, str(wd)]).returncode:
        subprocess.run(["git", "clone", "-q", "--depth", "1", url, str(wd)], check=True)
        subprocess.run(["git", "-C", str(wd), "checkout", "-q", "--orphan", BRANCH], check=True)
        subprocess.run(["git", "-C", str(wd), "rm", "-rqf", "."], check=False)
    (wd / slug).mkdir(exist_ok=True); (wd / slug / "video.mp4").write_bytes(Path(video).read_bytes())
    for c in (["config", "user.email", "bot@users.noreply.github.com"], ["config", "user.name", "bot"], ["add", "-A"], ["commit", "-qm", f"3d {slug}"], ["push", "-q", "origin", BRANCH]):
        subprocess.run(["git", "-C", str(wd)] + c, check=True)
    return f"https://raw.githubusercontent.com/{REPO}/{BRANCH}/{slug}/video.mp4"


def main(video, titulo, legenda, slug=None):
    slug = re.sub(r"[^a-z0-9]+", "-", (slug or titulo).lower()).strip("-")[:40] or "video"
    postar = os.environ.get("POSTAR") == "1"; canal = os.environ.get("CANAL3D_ID", "").strip()
    if postar and not canal:
        sys.path.insert(0, str(Path(__file__).parent)); import ceo as _cz; canal = _cz.canal_zeca()   # sem secret: acha o canal pelo nome
    assert Path(video).stat().st_size > 200_000, "video pequeno demais"
    if postar:   # trava do CEO: precisa de ceo.json com decisao=aprovar e o hash deste mesmo video (CEO_OBRIGATORIO=0 desliga)
        if os.environ.get("CEO_OBRIGATORIO", "1") != "0":
            sys.path.insert(0, str(Path(__file__).parent)); import ceo
            if ceo.cmd_verificar(video, os.environ.get("CEO_OK_JSON") or str(Path(video).parent / "ceo.json")) != 0:
                sys.exit("BLOQUEADO: o CEO nao aprovou este video")
    if postar and canal and os.environ.get("CEO_OBRIGATORIO", "1") != "0":   # ordem das partes: Parte N so depois da N-1
        import ceo as _c
        ok, motivo = _c.parte_anterior_ok(canal, titulo)
        print("ordem das partes:", motivo)
        if not ok: sys.exit("BLOQUEADO: " + motivo)
    ultimo = datetime.now(timezone.utc) + timedelta(hours=1)
    if postar and canal:
        sys.path.insert(0, str(Path(__file__).parent)); import ceo as _c2
        for nd in _c2.posts_canal(canal):
            if nd["status"] in ("scheduled", "draft") and nd["dueAt"]:
                ultimo = max(ultimo, datetime.fromisoformat(nd["dueAt"].replace("Z", "+00:00")))
    due = proximo_slot(ultimo)
    print(f"{'POSTAR' if postar else 'SIMULACAO'}: '{titulo}' ({Path(video).stat().st_size // 1024} KB) -> {due.isoformat()} canal={'definido' if canal else 'FALTA CANAL3D_ID'}")
    print("legenda:", legenda)
    if not postar: print("simulacao: nada enviado. Use POSTAR=1 para postar."); return
    assert canal, "defina CANAL3D_ID"
    link = publicar_media(video, slug); time.sleep(5)
    r = gql(M_POST, {"i": {"channelId": canal, "schedulingType": "automatic", "mode": "customScheduled", "dueAt": due.isoformat(), "text": legenda, "aiAssisted": True,
                           "assets": [{"video": {"url": link, "metadata": {"thumbnailOffset": 1500}}}], "metadata": {"tiktok": {"isAiGenerated": True, "title": titulo[:90]}}}})["createPost"]
    assert r["__typename"] == "PostActionSuccess", r
    print("agendado:", r["post"])


if __name__ == "__main__":
    a = sys.argv; main(a[1], a[2], a[3], a[4] if len(a) > 4 else None)
