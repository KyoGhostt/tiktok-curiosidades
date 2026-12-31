"""Serie 2D 'Nessa cidade...' (mascote Zeca): gera -> QA -> CEO revisa (ate 3 rodadas) -> agenda, SEMPRE na ordem das partes.
Uso: serie2d.py [qtd=3] [postar=nao|sim]      (postar=nao: so gera e revisa, NAO agenda e NAO grava estado)
Regras: 1 parte por historia por execucao (a Parte N so existe depois da N-1 estar agendada); max 5 historias ativas;
Parte 1 reprovada = historia descartada; parte N reprovada = tenta de novo na proxima execucao (2 falhas = descarta);
CEO fora do ar = para tudo (nunca aprova no escuro). Estado: CEO_DIR/serie2d.json (branch `ceo`)."""
import json, os, re, subprocess, sys, time
from datetime import datetime
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ceo, chain2d

W = Path("/tmp/s2d"); EST = ceo.CEO_DIR / "serie2d.json"
TOTAL = int(os.environ.get("PARTES_POR_HISTORIA", "1")); MAX_ATIVAS = 5; RODADAS = 3
ROOT = Path(__file__).resolve().parent.parent


def sh(cmd, env=None, check=False):
    e = dict(os.environ); e.update(env or {})
    r = subprocess.run(cmd, shell=isinstance(cmd, str), cwd=ROOT, env=e, capture_output=True, text=True)
    if check and r.returncode: raise RuntimeError((r.stdout + r.stderr)[-400:])
    return r


def novo_tema(est):
    usados = [h["tema"] for h in est["historias"]][-40:]
    sis = ("Voce cria regras absurdas para a serie animada 'Nessa cidade, ...'. Responda SO JSON {\"regra\":\"...\"}: frase curta (4-9 palavras) em PT-BR, "
           "minuscula, sem 'Nessa cidade' no inicio, uma regra do COTIDIANO (casa, familia, vizinhos, escola, horario) com um detalhe estranho, nada de objetos bizarros; simples e MUITO visual, que rende UM video completo de ~100s com misterio e um twist final forte. "
           "Exemplos reais que viralizaram: todo mundo mora num predio so / todo filho e a cara do pai / as nove da noite todo pai manda o filho brincar la fora / e proibido bater palmas / "
           "toda familia tem uma palavra secreta / so pode falar cem palavras por dia / cada rua e um dia da semana. Prefira regras de familia, vizinhos, horario ou palavras: simples, com misterio e twist.")
    d, _ = chain2d.pergunta(sis, "Ja usadas (nao repita nem parecido): " + json.dumps(usados, ensure_ascii=False), tokens=300,
                            validar=lambda d: (_ for _ in ()).throw(ValueError("regra curta")) if len(str(d.get("regra", ""))) < 10 else None)
    return "Nessa cidade, " + str(d["regra"]).strip().rstrip(".")


def escolher_itens(est, qtd):
    ativas = [h for h in est["historias"] if h["status"] == "ativa"]
    ativas.sort(key=lambda h: h.get("inicio", ""))
    itens = [(h, len(h["feitas"]) + 1) for h in ativas[:qtd]]
    while len(itens) < qtd and len(ativas) + sum(1 for h, _ in itens if not h["feitas"]) < MAX_ATIVAS:
        h = {"id": datetime.now().strftime("%m%d%H%M%S") + str(len(est["historias"])), "tema": novo_tema(est), "total": TOTAL, "status": "ativa",
             "feitas": [], "falhas": 0, "inicio": datetime.now().isoformat(timespec="minutes")}
        est["historias"].append(h); itens.append((h, 1))
    return itens


def vagas_buffer(qtd):
    """O Buffer gratis aceita 10 agendados por canal."""
    canal = ceo.canal_zeca()
    import buffer_post as bp
    n = sum(1 for nd in ceo.posts_canal(canal) if nd["status"] in ("scheduled", "draft"))
    print(f"fila do canal: {n} agendados"); return max(0, min(qtd, 10 - n))


def produzir(h, parte, postar):
    canal_id = ceo.canal_zeca() if postar else ""
    """Retorna ('agendado'|'simulado'|'descartar'|'tentar_depois'|'ceo_off', info)."""
    ultima = parte >= h["total"]; slug = f"{h['id']}-p{parte}"; rot = W / f"{slug}.json"; out = W / f"o-{slug}"
    ctx = W / f"ctx-{h['id']}.txt"
    ctx.write_text("\n".join(f"PARTE {f['parte']}: {f['resumo']}" for f in h["feitas"]))
    env = {"TOTAL_PARTES": str(h["total"]), "ULTIMA": "1" if ultima else "0", "CONTEXTO": str(ctx), "NP": "4"}
    fb = ceo.CEO_DIR / "feedback" / "ultimo.json"
    if fb.exists(): fb.unlink()                          # pedidos de outro video nao valem aqui
    motivo = "?"
    for rodada in range(1, RODADAS + 1):
        print(f"\n=== {h['tema']} (Parte {parte}/{h['total']}) rodada {rodada} ===", flush=True)
        r = sh(["python3", "2d/roteiro_ia.py", h["tema"], str(rot), str(parte)], env)
        print(r.stdout[-300:], r.stderr[-300:])
        if r.returncode: motivo = "roteiro: " + (r.stdout + r.stderr)[-150:]; continue
        subprocess.run(["rm", "-rf", str(out)])
        r = sh(["python3", "2d/gerar.py", str(rot), str(out)], env)
        if r.returncode: motivo = "render: " + (r.stdout + r.stderr)[-150:]; print(motivo); continue
        r = sh(["python3", "2d/pacote.py", str(rot), str(out)], env)
        post = json.loads((out / "post.json").read_text())
        if not post.get("qa_ok"):
            falhas = [k for k, v in post["checks"].items() if not v]; motivo = f"QA automatico falhou: {falhas}"; print(motivo)
            ceo.sj(ceo.CEO_DIR / "feedback" / "ultimo.json", {"decisao": "melhorar", "problemas": [{"onde": "geral", "problema": motivo}],
                   "melhorias": [{"alvo": "roteiro", "pedido": "corrigir: " + ", ".join(falhas) + " (duracao 60-120s, sem quadro vazio)"}]})
            continue
        if not postar:   # simulacao: guarda o video de cada rodada para o dono assistir
            sh(["gh", "release", "create", f"rascunho-{slug}-r{rodada}-{datetime.now().strftime('%H%M%S')}", str(out / "video.mp4"), str(out / "post.json"), str(rot), "--prerelease", "--title", f"rascunho {slug} rodada {rodada}"])
        rc = ceo.cmd_revisar(str(out / "video.mp4"), str(rot), str(out / "post.json"), "zeca", rodada, str(out / "ceo.json"))
        if rc == 5: return "ceo_off", "CEO indisponivel"
        if rc == 4: return "descartar", "CEO reprovou"
        if rc == 3: motivo = "CEO devolveu (rodada %d)" % rodada; continue
        # aprovado
        c = json.loads((out / "ceo.json").read_text())
        leg = c.get("legenda_revisada")
        if leg and f"Parte {parte}" in leg and len(leg) <= 300:
            post["legenda"] = leg; (out / "post.json").write_text(json.dumps(post, ensure_ascii=False, indent=1))
        titulo = json.loads(rot.read_text())["titulo"]
        tag = f"serie2d-{slug}-{datetime.now().strftime('%H%M%S')}"
        sh(["gh", "release", "create", tag, str(out / "video.mp4"), str(out / "post.json"), str(out / "ceo.json"), str(rot), "--prerelease", "--title", titulo])
        r = sh(["python3", "src/postar3d.py", str(out / "video.mp4"), titulo, post["legenda"], slug], {"POSTAR": "1" if postar else "0", "CANAL3D_ID": canal_id})
        print((r.stdout + r.stderr)[-500:])
        if r.returncode: return "tentar_depois", "postagem bloqueada: " + (r.stdout + r.stderr).strip().splitlines()[-1][:160]
        resumo = " ".join(b["texto"] for b in json.loads(rot.read_text())["beats"])[:1100]
        h["feitas"].append({"parte": parte, "titulo": titulo, "resumo": resumo, "nota": c.get("nota"), "release": tag, "data": datetime.now().isoformat(timespec="minutes")})
        return ("agendado" if postar else "simulado"), f"{titulo} (nota {c.get('nota')}, {tag})"
    return "tentar_depois", motivo


def main(qtd=3, postar=False):
    W.mkdir(parents=True, exist_ok=True); ceo.CEO_DIR.mkdir(parents=True, exist_ok=True)
    est = ceo.lj(EST, {"historias": []})
    qtd = vagas_buffer(qtd) if postar else qtd
    if qtd <= 0:
        print("fila do Buffer cheia: nada a fazer"); return 0
    resumo = []
    for h, parte in escolher_itens(est, qtd):
        try:
            res, info = produzir(h, parte, postar)
        except Exception as e:
            res, info = "tentar_depois", f"erro: {str(e)[:160]}"
        print(f">>> {res}: {info}")
        resumo.append(f"{'✅' if res in ('agendado', 'simulado') else '⚠️'} {h['tema']} P{parte}: {res} — {info}")
        if res == "ceo_off": break
        if res == "descartar": h["status"] = "descartada"
        elif res == "tentar_depois":
            h["falhas"] = h.get("falhas", 0) + 1
            if h["falhas"] >= 2: h["status"] = "descartada"
        elif len(h["feitas"]) >= h["total"]: h["status"] = "completa"
        if postar: ceo.sj(EST, est)                        # so grava o estado quando agendou de verdade
    ceo.telegram(("🎬 Serie 2D (" + ("AGENDANDO" if postar else "SIMULACAO") + ")\n") + "\n".join(resumo))
    if postar: ceo.sj(EST, est)
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    sys.exit(main(int(a[0]) if a else 3, (a[1] if len(a) > 1 else "nao") == "sim"))
