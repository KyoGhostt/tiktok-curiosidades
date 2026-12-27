"""CEO da rede de canais (IA da NVIDIA). Ele NAO produz: ele decide.

  relatorio   le views/likes/comentarios/shares/tempo assistido de TODOS os canais no Buffer, compara com a semana anterior,
              da nota por canal, escreve DIRETRIZES (os roteiristas leem) e avisa o dono no Telegram.
  revisar     assiste um video pronto (8 quadros descritos pelo Gemini + roteiro + QA + legenda + numeros do canal) e decide:
              aprovar | melhorar (devolve com pedidos concretos) | reprovar. Grava ceo.json com o hash do video.
  fila        revisa o TEXTO (titulo/legenda/horario) dos posts agendados de todos os canais.
  verificar   confere se um video tem aprovacao valida do CEO (usado antes de postar).

Economia (o dono usa a NVIDIA em outro projeto): 1 chamada por relatorio, 1 por revisao, teto diario CEO_MAX_CHAMADAS_DIA (24).
Se a NVIDIA falhar ou o teto acabar, o CEO NAO aprova no escuro: o video fica em espera e o dono recebe aviso.
Estado em CEO_DIR (branch `ceo`): relatorios, diretrizes.md, memoria.json, orcamento.json, modelos.json, aprovados/.
"""
import tempfile, base64, hashlib, json, os, re, statistics, subprocess, sys, time
from datetime import datetime, timedelta, timezone
from pathlib import Path
import requests

NV = os.environ.get("NVIDIA_BASE", "https://integrate.api.nvidia.com/v1")
CEO_DIR = Path(os.environ.get("CEO_DIR", "/tmp/ceo"))
MAX_DIA = int(os.environ.get("CEO_MAX_CHAMADAS_DIA", "24"))
NOTA_MIN = float(os.environ.get("CEO_NOTA_MIN_ZECA", "6"))   # Zeca: comeca em 6 (dono: 'posta e vai melhorando'); subir p/ 7 quando o nivel subir
NOTA_MIN_HIST = 6.0   # canais PT/ES (historias reais): so barra problema serio
TZ = timezone(timedelta(hours=-3))

# ordem de preferencia (regex em minusculas contra o id do modelo)
PREF_VISAO = [r"nemotron.*(vl|vision)", r"gemma-3-12b", r"llama-3\.2-90b-vision", r"gemma-3-4b", r"cosmos-reason", r"nano-omni", r"qwen.*vl", r"gemma-3", r"llama-3\.2-11b-vision", r"phi-4-multimodal", r"vision", r"-vl"]
PREF_TEXTO = [r"gemma-3-12b", r"nemotron-3\.5-lightning", r"nemotron-3-ultra", r"nemotron-super", r"llama-3\.3-70b", r"gemma-3-12b", r"qwen", r"kimi", r"glm", r"deepseek", r"gpt-oss", r"mistral", r"llama", r"nemotron"]
EVITAR = r"embed|rerank|guard|safety|reward|parse|clip|retriev|nemoguard|content-safety|topic|ocr|asr|tts|riva|bge|nv-"

PERSONA = """Voce e o CEO de uma empresa de canais de TikTok (Curioso em Alta PT-BR, Curioso en Alza ES e o canal animado do mascote Zeca 'Nessa cidade...').
Voce nao produz nada: voce DECIDE. Pensa em crescimento real (views, tempo assistido, comentarios, compartilhamentos, seguidores), em qualidade e em seguranca da marca.
Regras da empresa: historias reais da comunidade primeiro (IA so se faltar relato); nunca dar credito a canais de gameplay nas legendas; nada de conteudo
sensivel (violencia grafica, odio, saude/dinheiro como conselho, menores, desinformacao); respeitar regras do TikTok (rotulo de conteudo de IA).
Seja direto, exigente e especifico: nada de elogio vazio, nada de 'melhorar o ritmo' sem dizer ONDE e COMO. Responda SEMPRE em portugues do Brasil e SO em JSON valido."""


class CEOIndisponivel(Exception):
    pass


# ---------------------------------------------------------------- utilidades
def lj(p, padrao):
    try:
        return json.loads(Path(p).read_text())
    except Exception:
        return padrao


def sj(p, d):
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    Path(p).write_text(json.dumps(d, ensure_ascii=False, indent=1))


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def json_de(txt):
    """Extrai o primeiro objeto JSON de uma resposta (modelos as vezes cercam com texto ou ```)."""
    txt = re.sub(r"<think>.*?</think>", "", txt or "", flags=re.S)
    i = txt.find("{")
    if i < 0:
        raise ValueError("sem JSON")
    prof = 0; ins = False; esc = False
    for j in range(i, len(txt)):
        c = txt[j]
        if ins:
            esc = (c == "\\" and not esc)
            if c == '"' and not esc: ins = False
            if c != "\\": esc = False
        elif c == '"': ins = True
        elif c == "{": prof += 1
        elif c == "}":
            prof -= 1
            if prof == 0:
                return json.loads(txt[i:j + 1])
    raise ValueError("JSON incompleto")


def telegram(msg):
    try:
        import telegram as tg
        if tg.configured():
            tg.send_message(msg)
    except Exception as e:
        print("telegram falhou:", str(e)[:120])


# ---------------------------------------------------------------- NVIDIA (com orcamento)
def gastar():
    p = CEO_DIR / "orcamento.json"
    hoje = datetime.now(TZ).strftime("%Y-%m-%d")
    o = lj(p, {})
    if o.get("dia") != hoje:
        o = {"dia": hoje, "n": 0}
    if o["n"] >= MAX_DIA:
        raise CEOIndisponivel(f"teto diario de {MAX_DIA} chamadas a NVIDIA atingido")
    o["n"] += 1
    sj(p, o)


def chave():
    k = (os.environ.get("NVIDIA_API_KEY") or "").strip()
    if not k:
        raise CEOIndisponivel("NVIDIA_API_KEY nao configurada")
    return k


def escolher(ids, prefs, ruins):
    for rx in prefs:
        for i in ids:
            if re.search(rx, i.lower()) and not re.search(EVITAR, i.lower()) and i not in ruins:
                return i
    return None


def modelo(tipo, forcar=False):
    """tipo: 'visao' | 'texto'. Descobre em /models (lista, sem gerar texto) e guarda; troca sozinho se um modelo for aposentado."""
    env = os.environ.get("CEO_MODELO_" + tipo.upper())
    if env:
        return env
    p = CEO_DIR / "modelos.json"
    m = lj(p, {"ruins": []})
    pv = hashlib.md5((repr(PREF_VISAO) + repr(PREF_TEXTO)).encode()).hexdigest()[:8]
    if m.get("pv") != pv:      # preferencias mudaram no codigo: escolhe de novo
        m["pv"] = pv; m["visao"] = m["texto"] = None; forcar = True
    if m.get(tipo) and not forcar:
        return m[tipo]
    r = requests.get(NV + "/models", headers={"Authorization": f"Bearer {chave()}"}, timeout=30)
    if not r.ok:
        raise CEOIndisponivel(f"/models HTTP {r.status_code}")
    ids = [x["id"] for x in r.json().get("data", [])]
    m["catalogo"] = len(ids); m["ids"] = sorted(ids)
    for t, prefs in (("visao", PREF_VISAO), ("texto", PREF_TEXTO)):
        if t == tipo or not m.get(t):
            m[t] = escolher(ids, prefs, m["ruins"]) or m.get(t)
    if tipo == "texto" and not m.get("texto"): m["texto"] = m.get("visao")   # ultimo recurso: o modelo de visao tambem conversa
    sj(p, m)
    if not m.get(tipo):
        raise CEOIndisponivel(f"nenhum modelo de {tipo} disponivel na NVIDIA")
    return m[tipo]


def marcar_ruim(tipo, mod):
    """Modelo aposentado (404/410) ou fora do ar (5xx repetido): sai da escolha de hoje e o proximo da lista assume."""
    p = CEO_DIR / "modelos.json"; m = lj(p, {"ruins": []}); hoje = datetime.now(TZ).strftime("%Y-%m-%d")
    if m.get("ruins_dia") != hoje: m["ruins"] = []; m["ruins_dia"] = hoje
    m["ruins"].append(mod); m[tipo] = None; sj(p, m)


def perguntar(tipo, msgs, tokens=1500):
    tokens = max(tokens, 4000)   # modelos que "pensam" gastam tokens antes do JSON
    ultimo = "?"
    for tentativa in range(3):    # ate 3 modelos diferentes; cada chamada gasta o orcamento diario
        mod = modelo(tipo, forcar=tentativa > 0)
        gastar()
        body = {"model": mod, "temperature": 0.3, "max_tokens": tokens, "messages": [{"role": "system", "content": PERSONA + "\ndetailed thinking off"}] + msgs}
        if re.search(r"nemotron|qwen|glm|kimi", mod.lower()): body["chat_template_kwargs"] = {"enable_thinking": False}   # sem "pensar alto" (gasta tokens)
        try:
            r = requests.post(NV + "/chat/completions", headers={"Authorization": f"Bearer {chave()}"}, json=body, timeout=100)
            if r.status_code in (400, 422) and "chat_template_kwargs" in body:    # o modelo nao aceita o campo: tenta sem
                body.pop("chat_template_kwargs"); gastar()
                r = requests.post(NV + "/chat/completions", headers={"Authorization": f"Bearer {chave()}"}, json=body, timeout=100)
            if r.status_code in (429, 500, 502, 503, 504):     # falha passageira: espera e tenta o MESMO modelo 1 vez
                time.sleep(30); gastar()
                r = requests.post(NV + "/chat/completions", headers={"Authorization": f"Bearer {chave()}"}, json=body, timeout=100)
        except requests.RequestException as e:
            ultimo = f"{mod} rede: {str(e)[:80]}"; marcar_ruim(tipo, mod); continue
        if not r.ok:
            ultimo = f"{mod} HTTP {r.status_code}: {r.text[:110]}"
            if r.status_code in (404, 410, 429, 500, 502, 503, 504): marcar_ruim(tipo, mod); continue
            raise CEOIndisponivel(ultimo)
        try:
            ch = r.json()["choices"][0]; msg = ch["message"]
            return json_de(msg.get("content") or msg.get("reasoning_content") or ""), mod
        except Exception as e:
            ultimo = f"{mod}: resposta sem JSON valido (fim={ch.get('finish_reason') if 'ch' in dir() else '?'}; inicio={str((msg.get('content') or msg.get('reasoning_content') or '') if 'msg' in dir() else r.text)[:160]!r})"
            msgs = msgs + [{"role": "user", "content": "Sua resposta nao era JSON valido. Responda de novo SO com o JSON pedido."}]
    raise CEOIndisponivel(ultimo)


# ---------------------------------------------------------------- numeros dos canais
Q_POSTS = """query($o:OrganizationId!,$s:DateTime!){posts(first:100,input:{organizationId:$o,
  filter:{dueAt:{start:$s}},sort:[{field:dueAt,direction:desc}]}){edges{node{id status dueAt sentAt text channelId
  metrics{type value}}}}}"""


def coletar(dias=45):
    import buffer_post as bp
    canais, posts = {}, []
    for o in bp.gql(bp.Q_ORG)["account"]["organizations"]:
        for c in bp.gql(bp.Q_CHANNELS, {"o": o["id"]})["channels"]:
            canais[c["id"]] = f'{c["name"]} ({c["service"]})' + (" [desconectado]" if c.get("isDisconnected") else "")
        ini = (datetime.now(timezone.utc) - timedelta(days=dias)).strftime("%Y-%m-%dT%H:%M:%SZ")
        for e in bp.gql(Q_POSTS, {"o": o["id"], "s": ini})["posts"]["edges"]:
            n = e["node"]; n["m"] = {m["type"]: m["value"] for m in (n.get("metrics") or [])}
            posts.append(n)
    return canais, posts


def resumo_canais(canais, posts):
    agora = datetime.now(timezone.utc)
    dt = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))
    out = {}
    for cid, nome in canais.items():
        ps = [p for p in posts if p.get("channelId") == cid]
        env = [p for p in ps if p["status"] == "sent" and p.get("sentAt")]
        # so conta post com 36 h+ (as metricas do Buffer atualizam 1x por dia)
        mad = [p for p in env if dt(p["sentAt"]) < agora - timedelta(hours=36)]
        v = lambda p: p["m"].get("views", 0)
        sem = lambda a, b: [p for p in mad if agora - timedelta(days=b) <= dt(p["sentAt"]) < agora - timedelta(days=a)]
        a7, b7 = sem(0, 7), sem(7, 14)
        med = lambda xs: round(sum(v(p) for p in xs) / len(xs)) if xs else None
        def linha(p):
            m = p["m"]
            return {"texto": p["text"][:70].replace("\n", " "), "dia": p["sentAt"][:10], "views": v(p), "likes": m.get("reactions", 0), "com": m.get("comments", 0),
                    "shares": m.get("shares", 0), "seg_assistidos": round(m.get("averageTimeWatched") or 0, 1)}
        rank = sorted(mad, key=v, reverse=True)
        tot = sum(v(p) for p in mad)
        out[nome] = {
            "agendados": sum(1 for p in ps if p["status"] in ("scheduled", "draft")), "enviados_45d": len(env), "maduros": len(mad),
            "views_total": tot, "views_media": med(mad), "views_mediana": round(statistics.median([v(p) for p in mad])) if mad else None,
            "media_7d": med(a7), "media_7d_anterior": med(b7), "n_7d": len(a7),
            "engaj": round(sum(p["m"].get("reactions", 0) + 2 * p["m"].get("comments", 0) + 3 * p["m"].get("shares", 0) for p in mad) / max(tot, 1), 4),
            "seg_assistidos_medio": round(sum((p["m"].get("averageTimeWatched") or 0) for p in mad) / len(mad), 1) if mad else None,
            "melhores": [linha(p) for p in rank[:3]], "piores": [linha(p) for p in rank[-3:]] if len(rank) > 3 else [],
        }
    return out


# ---------------------------------------------------------------- relatorio diario
def minutagem():
    """Retencao/duracao por historia (feito pelo cerebro.py na branch `analises`): resumo curto por idioma. Vazio se a branch nao foi carregada."""
    base = Path(os.environ.get("ANALISES_DIR", "/tmp/analises")); out = {}
    for lg in ("pt", "es"):
        h = lj(base / lg / "historias.json", [])
        if not h: continue
        h = [x for x in h if x.get("ret") is not None and x.get("views_media") is not None]
        if not h: continue
        por_dur = {}
        for x in h: por_dur.setdefault(x.get("dur"), []).append(x)
        quedas = []   # retencao da ultima parte vs a primeira: o publico segue a serie?
        for x in h:
            ps = [q.get("ret") for q in x.get("partes", []) if q.get("ret") is not None]
            if len(ps) >= 2: quedas.append(ps[-1] - ps[0])
        top = sorted(h, key=lambda x: -(x.get("r") or 0))
        fmt = lambda x: {"titulo": x["titulo"][:50], "partes": f"{x.get('enviadas')}/{x.get('n')}", "dur_min": x.get("dur"), "tema": x.get("tema"),
                         "views_media": x.get("views_media"), "retencao": x.get("ret"), "nota": x.get("r")}
        out[lg] = {"historias": len(h), "retencao_media": round(statistics.mean(x["ret"] for x in h), 3),
                   "por_duracao_min": {str(k): {"n": len(v), "retencao": round(statistics.mean(i["ret"] for i in v), 3), "views_media": round(statistics.mean(i["views_media"] for i in v))} for k, v in por_dur.items()},
                   "variacao_retencao_ultima_vs_primeira_parte": round(statistics.mean(quedas), 3) if quedas else None,
                   "melhores": [fmt(x) for x in top[:4]], "piores": [fmt(x) for x in top[-4:]]}
    return out


def cmd_relatorio():
    canais, posts = coletar()
    dados = resumo_canais(canais, posts)
    try: ret = minutagem()
    except Exception as e: ret = {}; print("aviso: minutagem indisponivel:", str(e)[:100])
    mem = lj(CEO_DIR / "memoria.json", {"relatorios": []})
    hoje = datetime.now(TZ).strftime("%Y-%m-%d")
    ant = mem["relatorios"][-3:]
    dire = (CEO_DIR / "diretrizes.md").read_text()[:1500] if (CEO_DIR / "diretrizes.md").exists() else "(nenhuma ainda)"
    prompt = ("NUMEROS DOS CANAIS (Buffer, ultimos 45 dias; 'maduros' = posts com 36h+):\n" + json.dumps(dados, ensure_ascii=False) +
              "\n\nRETENCAO E MINUTAGEM POR HISTORIA (canais PT/ES; retencao = fracao assistida; 'dur_min' = minutos do video):\n" + json.dumps(ret, ensure_ascii=False) + "\n\nSEUS 3 RELATORIOS ANTERIORES (resumo):\n" + json.dumps(ant, ensure_ascii=False) +
              "\n\nDIRETRIZES EM VIGOR:\n" + dire +
              "\n\nCONTEXTO FIXO: 'curiosoemalta' = PT-BR e 'curiosoenalza' = ES (historias reais de Reddit narradas). 'nessacidade.zeca' = canal NOVO do mascote Zeca (animacao ficcional), "
              "recem-criado: sem historico nao e defeito, nao de nota baixa so por isso e nao diga 'desconectado' (ele esta conectado). Zeca usa ficcao ORIGINAL (NAO historias reais de Reddit) e a abertura dele e sempre 'Nessa cidade, <regra absurda>'. Voce NAO pode pausar nem apagar nada: so recomende.\n"
              "As diretrizes valem para PT/ES; nao invente regras novas de gancho fixo nem de fonte.")
    prompt += """

Faca o relatorio do dia. Responda SO este JSON:
{"resumo":"3 frases: como esta a empresa hoje",
 "canais":{"<nome do canal>":{"nota":0-10,"diagnostico":"1-2 frases com numeros","acao":"UMA acao concreta para esta semana"}},
 "diretrizes":["ate 8 regras curtas e imperativas para roteiristas/editores (ex: 'abrir com a regra absurda nos 2 primeiros segundos')"],
 "alertas":["problemas que exigem o dono (canal desconectado, fila vazia, queda forte, risco de politica)"],
 "decisoes_para_o_dono":["so o que realmente precisa dele"]}
Se um canal tem poucos dados (menos de 3 posts maduros), diga que ainda nao da pra concluir e NAO invente tendencia."""
    r, mod = perguntar("texto", [{"role": "user", "content": prompt}], tokens=1800)
    r["data"] = hoje; r["modelo"] = mod; r["numeros"] = dados
    sj(CEO_DIR / "relatorios" / f"{hoje}.json", r)
    dire = [str(x)[:160] for x in r.get("diretrizes", [])][:8]
    if dire:
        (CEO_DIR / "diretrizes.md").write_text(f"# Diretrizes do CEO ({hoje})\n" + "\n".join(f"- {d}" for d in dire) + "\n")
    mem["relatorios"] = (mem["relatorios"] + [{"data": hoje, "resumo": r.get("resumo", "")[:300], "notas": {k: v.get("nota") for k, v in r.get("canais", {}).items()},
                                              "views_media": {k: v["views_media"] for k, v in dados.items()}}])[-30:]
    sj(CEO_DIR / "memoria.json", mem)
    L = [f"📊 CEO — {hoje}", r.get("resumo", "")]
    for k, v in r.get("canais", {}).items():
        L.append(f"• {k}: {v.get('nota')}/10 — {v.get('acao', '')}")
    for a in r.get("alertas", [])[:4]: L.append("⚠️ " + str(a))
    for a in r.get("decisoes_para_o_dono", [])[:3]: L.append("❓ " + str(a))
    texto = "\n".join(L); print(texto)
    (CEO_DIR / "relatorios" / f"{hoje}.md").write_text(texto)
    telegram(texto)


# ---------------------------------------------------------------- revisao de video
def quadros(video, n=8):
    """Uma imagem 4x2 com n quadros (um unico JPEG pequeno: serve para qualquer modelo de visao)."""
    out = CEO_DIR / "quadros.jpg"; out.parent.mkdir(parents=True, exist_ok=True)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video], capture_output=True, text=True).stdout.strip() or 0)
    fps = n / max(dur, 1)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-vf", f"fps={fps:.5f},scale=240:-2,tile=4x2", "-frames:v", "1", "-q:v", "6", str(out)], check=True)
    return base64.b64encode(out.read_bytes()).decode(), dur


def olhos_video(video, dur):
    """CEO ASSISTE o video inteiro (imagem + audio) pelo Gemini (envio direto do mp4). Retorna o mesmo formato de olhos()."""
    import base64
    import subprocess, tempfile
    leve = Path(tempfile.mkdtemp()) / "leve.mp4"   # comprime so p/ o CEO assistir (o video original nao muda)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-vf", "scale=540:-2,fps=15", "-c:v", "libx264", "-crf", "30", "-preset", "veryfast", "-c:a", "aac", "-b:a", "64k", str(leve)], check=False, timeout=180)
    dados = base64.b64encode((leve if leve.exists() else Path(video)).read_bytes()).decode()
    if len(dados) > 18_000_000: raise CEOIndisponivel("video grande demais p/ envio direto")
    pergunta = (f"Assista este video animado vertical de {dur:.0f}s COM O AUDIO. Descreva SO o que ve e ouve, sem opinar, em JSON: "
                '{"cenas":[{"tempo":"0-5s","cenario":"","personagens":"","legenda_na_tela":"texto lido","fala_ouvida":"","problema":"corte/sobreposicao/vazio/nenhum"}],'
                '"variedade_de_cenarios":"quantos cenarios diferentes","mascote_consistente":true,"texto_cortado_ou_ilegivel":["tempo: texto"],'
                '"audio":{"voz_clara":true,"voz_combina_com_legenda":true,"volume_ritmo":"","problemas_de_audio":["..."]},"gancho_3s":"o que acontece nos 3 primeiros segundos","final":"como termina","defeitos":["..."]}')
    corpo = {"contents": [{"parts": [{"inline_data": {"mime_type": "video/mp4", "data": dados}}, {"text": pergunta}]}],
             "generationConfig": {"temperature": 0.1, "maxOutputTokens": 4000, "responseMimeType": "application/json"}}
    ultimo = "sem chave Gemini"
    for k in (os.environ.get("GEMINI_API_KEY"), os.environ.get("GEMINI_API_KEY_2")):
        if not k: continue
        try:
            r = requests.post("https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent", headers={"x-goog-api-key": k.strip()}, json=corpo, timeout=240)
            if r.ok: return json_de(r.json()["candidates"][0]["content"]["parts"][0]["text"])
            ultimo = f"Gemini video HTTP {r.status_code}"
        except Exception as e:
            ultimo = f"Gemini video: {str(e)[:80]}"
    raise CEOIndisponivel(ultimo)


def olhos(img_b64, dur):
    """Os 'olhos' do CEO: Gemini (gratis, ja funciona) descreve os 8 quadros; a NVIDIA so DECIDE (1 chamada de texto). CEO_VISAO=nvidia usa o modelo de visao da NVIDIA."""
    pergunta = ("A imagem tem 8 quadros em ordem (esquerda->direita, cima->baixo) de um video animado vertical de " + f"{dur:.0f}s. Descreva SO o que ve, sem opinar, em JSON: "
                '{"quadros":[{"n":1,"cenario":"","personagens":"","legenda_na_tela":"texto lido","legivel":true,"problema_visual":"corte/sobreposicao/vazio/nenhum"}],'
                '"variedade_de_cenarios":"quantos cenarios diferentes","mascote_consistente":true,"texto_cortado_ou_ilegivel":["..."],"defeitos":["..."]}')
    msgs = [{"role": "user", "content": [{"type": "text", "text": pergunta}, {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + img_b64}}]}]
    ultimo = "sem chave Gemini"
    for k in (os.environ.get("GEMINI_API_KEY"), os.environ.get("GEMINI_API_KEY_2")):
        if not k: continue
        try:
            r = requests.post("https://generativelanguage.googleapis.com/v1beta/openai/chat/completions", headers={"Authorization": f"Bearer {k.strip()}"}, timeout=120,
                              json={"model": "gemini-2.5-flash", "temperature": 0.1, "max_tokens": 2500, "messages": msgs})
            if r.ok: return json_de(r.json()["choices"][0]["message"]["content"])
            ultimo = f"Gemini HTTP {r.status_code}"
        except Exception as e:
            ultimo = f"Gemini: {str(e)[:80]}"
    raise CEOIndisponivel("os olhos (visao) falharam: " + ultimo)


def contexto_canal(canal):
    rel = sorted((CEO_DIR / "relatorios").glob("*.json")) if (CEO_DIR / "relatorios").exists() else []
    if not rel:
        return "sem relatorio anterior"
    r = lj(rel[-1], {})
    for k, v in (r.get("numeros") or {}).items():
        if canal.lower() in k.lower():
            return json.dumps({"numeros": v, "diretriz": (r.get("canais", {}).get(k) or {})}, ensure_ascii=False)[:1800]
    return json.dumps({"resumo": r.get("resumo")}, ensure_ascii=False)[:600]


def cmd_revisar(video, roteiro, post, canal="zeca", rodada=1, saida=None):
    saida = Path(saida or Path(video).parent / "ceo.json")
    rot = lj(roteiro, {}); pj = lj(post, {})
    img, dur = quadros(video)
    if os.environ.get("CEO_VISAO") == "nvidia": r_obs = None
    else:
        try: r_obs = olhos_video(video, dur)
        except Exception as e:
            print("CEO: assistir video inteiro falhou (", str(e)[:100], ") -> usando 8 quadros", flush=True); r_obs = olhos(img, dur)
    fala = " | ".join(f"[{i}] {b.get('texto', '')} ({b.get('bg', '?')})" for i, b in enumerate(rot.get("beats", [])))[:3500]
    dire = "(nenhuma; o canal Zeca tem so as regras abaixo)" if str(canal).lower() == "zeca" else ((CEO_DIR / "diretrizes.md").read_text() if (CEO_DIR / "diretrizes.md").exists() else "(ainda sem diretrizes)")
    obs = json.dumps(r_obs, ensure_ascii=False)[:3000]
    zeca = str(canal).lower() == "zeca"
    nota_min = NOTA_MIN if zeca else NOTA_MIN_HIST
    fatos = ("FATOS FIXOS (nao conteste, nao invente): o mascote Zeca SEMPRE usa bone laranja, camisa amarela e crachá 'Z' (nao tem capacete). A serie 'Nessa cidade...' e ficcao\n"
             "original e humoristica: NAO exija fonte, Reddit ou credito. Hashtags como #fyp e #nessacidade sao permitidas. Fundos repetidos so contam se a lista de cenarios do roteiro repete muito.") if zeca else \
            ("FATOS FIXOS: este e um canal de HISTORIAS REAIS DE REDDIT narradas por voz sobre video de gameplay ao fundo (sem roteiro por beats aqui: julgue pelo que ve e ouve). "
             "O fundo de gameplay e proposital e nao e defeito; NAO exija credito a canal de gameplay; legenda 'Parte N de M' e normal. Foque em: seguranca de marca/politica, voz/audio ruim, "
             "legenda na tela cortada/ilegivel, historia confusa ou cortada no meio, final fraco. Pequenas imperfeicoes NAO justificam devolver.")
    texto = f"""REVISAO DE VIDEO ANTES DE POSTAR — canal: {canal} — rodada {rodada} de 3.
Titulo: {rot.get('titulo')}  | duracao {dur:.0f}s | QA automatico: {json.dumps(pj.get('checks', {}), ensure_ascii=False)} (qa_ok={pj.get('qa_ok')})
Legenda proposta: {pj.get('legenda')}
Numeros do canal: {contexto_canal(canal)}
Diretrizes gerais (vieram do relatorio dos canais PT/ES de historias reais; no canal Zeca valem SO como sugestao. IGNORE as que falam de gancho fixo, fonte/Reddit, hashtags proibidas ou metas de views):\n{dire}
REGRA DO CANAL ZECA (duracao alvo 55-120 s e 18-32 beats: NAO peca para cortar beats nem inventar frase de abertura): cada video abre com 'Nessa cidade, <regra absurda>' (esse e o gancho), sem exigir outra frase de abertura.
Roteiro (numero do beat, fala, cenario): {fala}
OBSERVACAO do video assistido (imagem e audio; feita por um assistente de visao; confie nela, nao invente o que nao esta aqui):\n{obs}

{fatos}
So aponte problema que apareca na OBSERVACAO VISUAL ou no roteiro acima; se nao ve evidencia, nao critique.
Avalie como quem vai pagar por isso: gancho nos 3 primeiros segundos, retencao (ritmo, repeticao, variedade de cenarios/personagens), clareza da historia,
twist/final que faz comentar, legibilidade da legenda na tela, consistencia do mascote, seguranca de marca/politica, legenda+hashtags, CTA, originalidade.
Responda SO este JSON:
{{"decisao":"aprovar|melhorar|reprovar","nota":0-10,"gancho":0-10,"retencao":0-10,"seguranca":"ok|risco: motivo",
 "problemas":[{{"onde":"beat N ou 'legenda' ou 'geral'","problema":"..."}}],
 "melhorias":[{{"alvo":"roteiro|cenario|legenda|voz|ritmo","pedido":"mudanca concreta e acionavel, citando o beat"}}],
 "legenda_revisada":"opcional: legenda melhor, com hashtags","motivo":"1-2 frases"}}
'aprovar' so se nota >= {nota_min:.0f} e seguranca ok. 'melhorar' devolve ao time com os pedidos. 'reprovar' SO por risco real de politica/marca. Qualidade fraca = 'melhorar' (mesmo na rodada 3)."""
    if r_obs is None:   # modo antigo: a NVIDIA olha direto
        msgs = [{"role": "user", "content": [{"type": "text", "text": texto.replace("{obs}", "(veja a imagem)")}, {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + img}}]}]
        r, mod = perguntar("visao", msgs, tokens=1500)
    else:
        r, mod = perguntar("texto", [{"role": "user", "content": texto}], tokens=1500)
    dec = str(r.get("decisao", "melhorar")).lower()
    if dec not in ("aprovar", "melhorar", "reprovar"): dec = "melhorar"
    try: nota = float(r.get("nota", 0))
    except Exception: nota = 0.0
    if dec == "aprovar" and (nota < nota_min or not str(r.get("seguranca", "ok")).lower().startswith("ok")):
        dec = "melhorar"; r["motivo"] = "(ajustado pelo codigo: nota abaixo do minimo ou risco de seguranca) " + str(r.get("motivo", ""))
    if dec == "melhorar" and rodada >= 2 and nota >= nota_min and str(r.get("seguranca", "ok")).lower().startswith("ok"):
        dec = "aprovar"; r["motivo"] = "(aprovado pelo codigo: nota minima atingida apos 1+ rodada de melhorias) " + str(r.get("motivo", ""))
    if dec == "melhorar" and rodada >= 3 and zeca:
        dec = "reprovar"
    r.update(decisao=dec, nota=nota, rodada=rodada, modelo=mod, video_sha256=sha(video), titulo=rot.get("titulo"), canal=canal,
             data=datetime.now(TZ).isoformat(timespec="minutes"))
    sj(saida, r)
    sj(CEO_DIR / "feedback" / "ultimo.json", {"decisao": dec, "melhorias": r.get("melhorias", []), "problemas": r.get("problemas", []), "legenda_revisada": r.get("legenda_revisada")})
    if dec == "aprovar":
        sj(CEO_DIR / "aprovados" / f"{r['video_sha256'][:16]}.json", {"titulo": rot.get("titulo"), "nota": nota, "data": r["data"]})
    icone = {"aprovar": "✅", "melhorar": "🔁", "reprovar": "⛔"}[dec]
    msg = f"{icone} CEO {dec.upper()} ({nota:.1f}/10, rodada {rodada}) — {rot.get('titulo')}\n{r.get('motivo', '')}"
    for m in r.get("melhorias", [])[:4]: msg += f"\n• [{m.get('alvo')}] {m.get('pedido')}"
    print(msg); telegram(msg)
    return {"aprovar": 0, "melhorar": 3, "reprovar": 4}[dec]


def cmd_verificar(video, ceojson=None):
    c = lj(ceojson or Path(video).parent / "ceo.json", None)
    ok = bool(c) and c.get("decisao") == "aprovar" and c.get("video_sha256") == sha(video)
    print("CEO aprovou este video" if ok else "SEM aprovacao valida do CEO (ausente, reprovado ou o video mudou depois da revisao)")
    return 0 if ok else 5



# ---------------------------------------------------------------- ordem das partes
def serie_parte(titulo):
    """'Nessa cidade, X (Parte 2)' -> ('nessa cidade, x', 2). Sem 'Parte' = (titulo, 1)."""
    m = re.search(r"\(?\s*Parte\s+(\d+)", titulo or "", re.I)
    base = re.split(r"\s*\(?\s*Parte\s+\d+", titulo or "", flags=re.I)[0]
    return re.sub(r"[^a-z0-9]+", " ", base.lower()).strip(), int(m.group(1)) if m else 1


def canal_zeca():
    """Id do canal do Zeca no Buffer: secret CANAL3D_ID se existir; senao procura pelo nome (NOME_CANAL3D, padrao nessacidade.zeca)."""
    c = os.environ.get("CANAL3D_ID", "").strip()
    if c: return c
    import buffer_post as bp
    return bp.tiktok_channel(os.environ.get("NOME_CANAL3D", "nessacidade.zeca"))


Q_ORD_F = "query($o:OrganizationId!,$c:ChannelId!){posts(first:100,input:{organizationId:$o,filter:{channelIds:[$c]},sort:[{field:dueAt,direction:desc}]}){edges{node{text status dueAt channelId}}}}"
Q_ORD_ORG = "query($o:OrganizationId!){posts(first:100,input:{organizationId:$o,sort:[{field:dueAt,direction:desc}]}){edges{node{text status dueAt channelId}}}}"


def posts_canal(canal_id):
    """Posts (texto, status, dueAt) de UM canal. Tenta o filtro por canal; se a API recusar, pega os da organizacao e filtra aqui."""
    import buffer_post as bp
    out = []
    for o in bp.gql(bp.Q_ORG)["account"]["organizations"]:
        try: ed = bp.gql(Q_ORD_F, {"o": o["id"], "c": canal_id})["posts"]["edges"]
        except Exception as e:
            print("aviso: filtro por canal recusado (", str(e)[:80], ") -> filtrando aqui", flush=True)
            ed = [x for x in bp.gql(Q_ORD_ORG, {"o": o["id"]})["posts"]["edges"] if x["node"].get("channelId") == canal_id]
        out += [x["node"] for x in ed]
    return out


def parte_anterior_ok(canal_id, titulo):
    """Regra de ouro: a Parte N so pode ser agendada depois que a Parte N-1 da MESMA historia ja esta agendada ou enviada no canal.
    A fonte da verdade e o proprio Buffer (nao depende de estado local). Retorna (ok, motivo)."""
    serie, n = serie_parte(titulo)
    if n <= 1:
        return True, "parte 1"
    import buffer_post as bp
    for nd in posts_canal(canal_id):
        if nd["status"] not in ("scheduled", "sent", "draft"): continue
        t = re.sub(r"[^a-z0-9]+", " ", (nd["text"] or "").lower())
        pm = re.search(r"\bparte (\d+)\b", t)   # a PRIMEIRA 'parte N' do texto e a propria parte (a legenda termina com 'Quer a Parte N+1?')
        if serie and serie in t and pm and int(pm.group(1)) == n - 1:
            return True, f"parte {n - 1} encontrada ({nd['status']}, {str(nd.get('dueAt'))[:16]})"
    return False, f"a Parte {n - 1} desta historia ainda NAO esta agendada/enviada neste canal"

# ---------------------------------------------------------------- fila agendada (texto)
Q_FILA = """query($o:OrganizationId!,$s:DateTime!){posts(first:100,input:{organizationId:$o,
  filter:{dueAt:{start:$s}},sort:[{field:dueAt,direction:asc}]}){edges{node{id status dueAt text channelId}}}}"""


def cmd_fila():
    import buffer_post as bp
    canais, itens = {}, []
    agora = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    for o in bp.gql(bp.Q_ORG)["account"]["organizations"]:
        for c in bp.gql(bp.Q_CHANNELS, {"o": o["id"]})["channels"]: canais[c["id"]] = c["name"]
        for e in bp.gql(Q_FILA, {"o": o["id"], "s": agora})["posts"]["edges"]:
            n = e["node"]
            if n["status"] in ("scheduled", "draft"): itens.append({"canal": canais.get(n["channelId"], "?"), "quando": (n.get("dueAt") or "")[:16], "texto": n["text"][:220]})
    if not itens:
        print("fila vazia"); telegram("⚠️ CEO: nenhum post agendado em nenhum canal."); return 0
    itens = itens[:40]
    r, _ = perguntar("texto", [{"role": "user", "content": "POSTS AGENDADOS (texto e horario):\n" + json.dumps(itens, ensure_ascii=False) +
        """\nRevise titulos/legendas/hashtags/horarios: repeticao, tom de spam, credito a canal de gameplay (proibido), risco de politica, buracos na grade (horas sem post).
Responda SO JSON: {"ok":true|false,"problemas":[{"canal":"","quando":"","problema":"","correcao":""}],"resumo":"1 frase"}"""}], tokens=1200)
    msg = f"🗂️ CEO revisou a fila ({len(itens)} posts): {r.get('resumo', '')}" + "".join(f"\n• {p.get('canal')} {p.get('quando')}: {p.get('problema')} → {p.get('correcao')}" for p in r.get("problemas", [])[:6])
    print(msg); telegram(msg)
    return 0


def main(a):
    CEO_DIR.mkdir(parents=True, exist_ok=True)
    if not a or a[0] in ("-h", "ajuda"):
        print(__doc__); return 0
    try:
        if a[0] == "relatorio": cmd_relatorio(); return 0
        if a[0] == "fila": return cmd_fila()
        if a[0] == "ordem":   # ordem <canal_id> "<titulo (Parte N)>"
            ok, m = parte_anterior_ok(a[1], a[2]); print(("OK: " if ok else "BLOQUEADO: ") + m); return 0 if ok else 6
        if a[0] == "verificar": return cmd_verificar(a[1], a[2] if len(a) > 2 else None)
        if a[0] == "revisar":   # revisar <video> <roteiro.json> <post.json> [canal] [rodada] [saida]
            return cmd_revisar(a[1], a[2], a[3], a[4] if len(a) > 4 else "zeca", int(a[5]) if len(a) > 5 else 1, a[6] if len(a) > 6 else None)
    except CEOIndisponivel as e:
        msg = f"⏸️ CEO indisponivel ({e}). Nada sera aprovado ate ele voltar."
        print(msg); telegram(msg)
        return 5
    print("comando desconhecido:", a[0]); return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))


def gate_video(video, titulo, legenda, canal):
    """Trava de aprovacao dos canais PT/ES antes de agendar. Retorna (codigo, motivo): 0 aprovado, 3/4 barrado, 5 CEO indisponivel.
    Guarda o resultado por hash do video (nao gasta NVIDIA de novo se a fila repetir o mesmo video)."""
    h = sha(video)[:16]; cache = CEO_DIR / "gate" / f"{h}.json"
    c = lj(cache, None)
    if c: return (0 if c.get("decisao") == "aprovar" else 4), "(cache) " + str(c.get("motivo", ""))
    tmp = Path(tempfile.mkdtemp()); rot = tmp / "r.json"; pj = tmp / "p.json"
    sj(rot, {"titulo": titulo, "beats": []}); sj(pj, {"legenda": legenda, "checks": {}, "qa_ok": True})
    try:
        rc = cmd_revisar(video, str(rot), str(pj), canal, 1, str(tmp / "ceo.json"))
    except CEOIndisponivel as e:
        return 5, str(e)[:160]
    c = lj(tmp / "ceo.json", {})
    if rc != 5: sj(cache, {"decisao": c.get("decisao"), "nota": c.get("nota"), "motivo": c.get("motivo"), "titulo": titulo, "data": c.get("data")})
    pedidos = "; ".join(str(m.get("pedido", ""))[:140] for m in (c.get("melhorias") or [])[:3])
    return rc, f"nota {c.get('nota')}: {str(c.get('motivo', ''))[:200]} | {pedidos}"
