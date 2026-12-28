"""Histórias estilo Reddit: busca relatos (RSS público) ou cria história original; adapta para PT-BR em 3 a 6 partes."""
import html, json, os, random, re, requests, time
from pathlib import Path
import xml.etree.ElementTree as ET
from config import OUT
import writer, lang

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
      "Accept": "application/atom+xml,application/xml,text/xml,*/*"}
SUBS = lang.L["subs"]   # PT: 12 comunidades (inclui r/desabafos); EN/ES: ver lang.py
PAUSA_S = 4   # o Reddit devolve 429 se os pedidos vierem rápido demais
HIST = OUT / "used_stories.json"   # por idioma: ESTADO_DIR/<lang> já separa (o workflow copia só o do idioma)
DEBUG = []

SYSTEM = """Você adapta histórias para vídeos narrados de TikTok no estilo "histórias do Reddit", em português do Brasil.
Narre em primeira pessoa, com linguagem falada brasileira natural e frases curtas. Mantenha os primeiros nomes comuns que já vêm no texto-base (ex.: João, Pedro, Letícia); só troque o nome se for estranho ao público ou raro. Remova
dados que identifiquem a pessoa (sobrenomes completos, @, links, telefones, endereços). Nomes de cidades e lugares podem ficar. Empresas reais só podem ficar se a história não as acuse de algo (evite difamação). Mantenha os fatos do texto-base,
pode condensar, mas NÃO invente acontecimentos importantes. Se não houver texto-base, crie uma história ORIGINAL de drama
cotidiano (família, trabalho, vizinhos, amizade, relacionamento) com conflito e reviravolta.
@@DIVISAO@@ Corte em pontos de suspense: toda parte, menos a última,
termina num gancho forte; a parte 1 começa com um gancho forte (a PRIMEIRA FRASE tem no máximo 12 palavras e é o fato mais chocante, sem apresentação nem contexto antes), jogando o ouvinte direto no fato mais chocante ou numa frase de impacto (sem cumprimento: NUNCA comece nenhuma parte com "Gente", "Galera", "Pessoal", "Oi", "Olá" nem chame o público; varie a primeira frase de cada história); a última parte traz o desfecho e termina com uma pergunta polêmica que divida opiniões ("quem estava certo?", "você perdoaria?").
ROTEIRO QUE PRENDE ATÉ O FIM (obrigatório): antes de escrever, defina uma PERGUNTA CENTRAL impactante, específica e intrigante (ex.: "o que ele
guardava no porão?", "quem mandou a mensagem?") que fica martelando na cabeça do ouvinte. Ela aparece nos primeiros segundos da parte 1,
ganha pistas e reviravoltas nas partes do meio SEM ser respondida, e só é respondida de verdade na última parte, com um desfecho que
surpreende e é coerente com tudo que veio antes (resposta genérica ou fraca é proibida). Cada parte: (1) abre já no fato mais forte, sem
preâmbulo e, nas partes 2 em diante, logo na 2ª frase um mini-resumo de até 15 palavras do que já aconteceu (para quem chegou direto nesta parte); (2) tem um mini-arco próprio com uma virada no meio, para quem chegou agora entender; (3) a cada ~100 palavras (uns 30 segundos) uma frase que renova a curiosidade ("mas o pior ainda estava por vir", "e foi aí que tudo mudou"), para ninguém sair; (4) termina com um gancho concreto sobre o que vem na próxima parte, nunca vago. A história precisa ter
um plot muito bom, com conflito forte, detalhes específicos e pelo menos uma reviravolta inesperada. Na última parte, inclua um detalhe
final que dê vontade de rever.
Rejeite com {"rejeitar": true} se envolver: menores de idade em situação sexual ou de abuso, violência gráfica, automutilação ou
suicídio, drogas pesadas, política ou partidos, discurso de ódio, ou pessoas públicas reais.
Responda APENAS em JSON válido: {"titulo": "título curto e chamativo, sem a palavra parte", "pergunta_central": "a pergunta intrigante da história", "genero_narrador": "m" ou "f",
"partes": [{"texto": str, "gancho_final": "4 a 8 palavras chamando para a próxima parte (vazio na última)"}, ... N itens],
"fundos": ["4 buscas em inglês de 1 a 2 palavras, de vídeo de fundo calmo, variado e com movimento, ex: rain window, night city, driving road, coffee shop"],
"tema": "UM destes, o que melhor descreve a história: trabalho, relacionamento, familia, vinganca, vizinhos, amizade, escola, drama"}"""


SYSTEM_I18N = """You adapt stories into narrated TikTok videos in the "Reddit stories" style, written in @@IDIOMA@@.
The source text is a real story told by a community member. Narrate in first person, in natural spoken @@IDIOMA@@ with short sentences.
Keep the common first names already in the source text (e.g. John, Emily, Maria); only swap a name if it is unusual or hard to pronounce, using @@NOMES@@. Remove only data that identifies the person (full surnames, @handles, links, phone numbers, street addresses). City and place names may stay. Keep real company names only if the story does not accuse them of wrongdoing (avoid defamation). Keep the facts of the
source text; you may condense but do NOT invent important events. If there is no source text, create an ORIGINAL everyday-drama story
(family, work, neighbors, friendship, relationships) with conflict and a twist.
@@DIVISAO@@ Cut at suspense points: every part except the last ends on a strong hook; part 1 starts with a strong hook (the FIRST SENTENCE is at most 12 words and is the most shocking fact, no introduction or setup before it), throwing the listener straight into the most
shocking fact or an impact line (no greetings: NEVER open any part with "Hey", "Hi", "Guys", "Hello" or address the audience; vary the first sentence of each story);
the last part brings the resolution and ends with a divisive question that splits opinions ("who was right?", "would you forgive?").
STORY THAT HOLDS UNTIL THE END (mandatory): before writing, define a striking, specific, intriguing CENTRAL QUESTION (e.g. "what was he hiding in the basement?",
"who sent the message?") that keeps nagging at the listener. It appears in the first seconds of part 1, gains clues and twists in the middle parts WITHOUT being answered, and is only
truly answered in the last part with a surprising ending coherent with everything before (a generic or weak answer is forbidden). Each part: (1) opens on the strongest fact, no preamble and, from part 2 on, a 15-word-max recap of what already happened in the 2nd sentence (for people landing straight on this part);
(2) has its own mini-arc with a turn in the middle, so someone arriving now understands; (3) every ~100 words (about 30 seconds) a line that renews curiosity ("but the worst was yet to come", "and that is when everything changed") so nobody leaves; (4) ends with a concrete hook about
the next part, never vague. The story needs a really good plot, strong conflict, specific details and at least one unexpected twist. In the last part include a final detail that makes people want to rewatch.
Reject with {"rejeitar": true} if it involves: minors in sexual or abuse situations, graphic violence, self-harm or suicide, hard drugs, politics or parties, hate speech, or real public figures.
Answer ONLY with valid JSON (the text fields are in @@IDIOMA@@, the "fundos" searches in English): {"titulo": "short catchy title, without the word part", "pergunta_central": "the intriguing question of the story",
"genero_narrador": "m" or "f", "partes": [{"texto": str, "gancho_final": "4 to 8 words calling for the next part (empty in the last)"}, ... N items],
"fundos": ["4 English searches of 1-2 words for calm, varied, moving background video, e.g.: rain window, night city, driving road, coffee shop"],
"tema": "ONE of these, whichever best describes the story: trabalho, relacionamento, familia, vinganca, vizinhos, amizade, escola, drama"}"""


def _used():
    return set(json.loads(HIST.read_text())) if HIST.exists() else set()


def _mark(i):
    u = _used(); u.add(i); HIST.write_text(json.dumps(sorted(u)))


def _clean(c):
    t = re.sub(r"<[^>]+>", " ", html.unescape(c))
    t = re.sub(r"submitted by.*$", "", t, flags=re.S)
    t = re.sub(r"\[(link|comments)\]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


API_FONTES = ["https://arctic-shift.photon-reddit.com/api/posts/search", "https://api.pullpush.io/reddit/search/submission/"]


def fetch_posts_api(sub, kind="top"):
    """Fonte 2 (arquivo publico do Reddit, sem chave). Usada quando o RSS do Reddit falha nos runners."""
    dias = 60 if lang.CODE != "pt" else 120
    ult = None
    for base in API_FONTES:
        try:
            if "arctic" in base:
                import datetime as _dt
                q = {"subreddit": sub, "limit": 100, "sort": "desc", "after": (_dt.date.today() - _dt.timedelta(days=dias)).isoformat()}
            else:
                q = {"subreddit": sub, "size": 100, "sort": "desc", "sort_type": "score", "after": f"{dias}d"}
            r = requests.get(base, params=q, headers=UA, timeout=40)
            DEBUG.append(f"api {base.split('/')[2]} r/{sub}: http {r.status_code}")
            r.raise_for_status()
            dados = r.json().get("data") or []
            dados = [d for d in dados if not d.get("over_18") and (d.get("selftext") or "").strip() not in ("", "[removed]", "[deleted]")]
            chave = "num_comments" if kind == "controversial" else "score"
            dados.sort(key=lambda d: d.get(chave) or 0, reverse=True)
            out = []
            for pos, d in enumerate(dados[:25]):
                link = "https://www.reddit.com" + (d.get("permalink") or f"/r/{sub}/comments/{d.get('id')}/")
                out.append({"id": link, "sub": sub, "kind": kind, "pos": pos, "title": d.get("title") or "", "text": _clean(d.get("selftext") or "")})
            if out:
                return out
        except Exception as e:
            ult = e
            DEBUG.append(f"api {base.split('/')[2]} falhou: {type(e).__name__}")
    raise RuntimeError(f"fontes de arquivo falharam: {ult}")


def fetch_posts(sub, kind="top"):
    try:
        return _fetch_rss(sub, kind)
    except Exception as e:
        DEBUG.append(f"rss falhou ({type(e).__name__}); tentando API de arquivo")
        return fetch_posts_api(sub, kind)


def _fetch_rss(sub, kind="top"):
    """kind: top (mais votados da semana) ou controversial (mais polêmicos da semana)."""
    for tentativa in range(3):
        r = requests.get(f"https://www.reddit.com/r/{sub}/{kind}/.rss?t={lang.L.get('periodo', 'week')}&limit=25", headers=UA, timeout=25)
        DEBUG.append(f"reddit r/{sub}/{kind}: http {r.status_code}")
        if r.status_code != 429:
            break
        time.sleep(12)
    r.raise_for_status()
    ns = {"a": "http://www.w3.org/2005/Atom"}
    out = []
    for pos, e in enumerate(ET.fromstring(r.content).findall("a:entry", ns)):
        link = e.find("a:link", ns).get("href")
        text = _clean(e.findtext("a:content", namespaces=ns) or "")
        out.append({"id": link, "sub": sub, "kind": kind, "pos": pos, "title": e.findtext("a:title", namespaces=ns) or "", "text": text})
    return out


def _nota(p):
    """Quanto mais polêmica e mais longa (= mais reviravoltas), melhor; topo do ranking também conta."""
    return ((2.0 if p["kind"] == "controversial" else 0) + min(len(p["text"]), 7000) / 3500 - p["pos"] * 0.05 + random.random() * 0.8
            + (3.0 if len(p["text"]) >= 5400 else 0)
            + (4.0 if len(p["text"]) >= 9000 else 0))   # relato bem longo = 2+ partes de 5 min (Parte 1..N, como no canal BR)   # relato com ~1000+ palavras rende um vídeo de 5 min sem encher linguiça


MULTI_CHARS = 8500   # ~1600+ palavras: rende 2 ou mais partes de 5 min ("Parte 1 de N")


_PREF = re.compile(r"\bboss|manager|coworker|co-worker|\bwork|\bjob\b|office|overtime|\bfired|revenge|payback|husband|\bwife|boyfriend|girlfriend|fianc|cheat|affair|in-laws|mother-in-law|jefe|trabajo|oficina|horas extra|venganza|marido|esposa|novi[oa]|suegra|chefe|trabalho|vingan|sogra|namorad|esposo", re.I)   # temas que mais renderam (BR e ES, 09/11): trabalho/chefe/vinganca/relacionamento


def _pref(p):
    return bool(_PREF.search(p["title"] + " " + p["text"][:600]))


_TEMAS_RX = {"trabalho": r"\bboss|manager|coworker|co-worker|\bwork|\bjob\b|office|overtime|\bfired|jefe|trabajo|oficina|chefe|trabalho",
             "vinganca": r"revenge|payback|venganza|vingan",
             "relacionamento": r"husband|\bwife|boyfriend|girlfriend|fianc|cheat|affair|marido|esposa|novi[oa]|namorad|esposo",
             "familia": r"in-laws|mother-in-law|\bsister|\bbrother|\bmom\b|\bdad\b|suegra|sogra|hermana|hermano"}


def _peso_tema(p):
    """Peso aprendido pelo cerebro para o tema deste relato (1.0 = neutro)."""
    pt = _cerebro().get("pesos_tema") or {}
    t = p["title"] + " " + p["text"][:800]
    for tema, rx in _TEMAS_RX.items():
        if re.search(rx, t, re.I): return pt.get(tema, 1.0)
    return pt.get("drama", 1.0)


def _longos_primeiro(lst):
    """Relatos longos (2+ partes) vêm antes; relato curto (1 parte só) só entra se não houver longo."""
    longos = [p for p in lst if len(p["text"]) >= MULTI_CHARS]
    curtos = [p for p in lst if len(p["text"]) < MULTI_CHARS]
    return sorted(longos, key=lambda p: (-_peso_tema(p), not _pref(p))) + sorted(curtos, key=lambda p: (-_peso_tema(p), not _pref(p)))


_FORTE = re.compile(r"suicid|kill myself|end my life|self[- ]harm|overdos|rape|molest|sobredosis|matarme|violaci[oó]n|me matar|estupro|automutila|sobredose", re.I)
_TITULO = re.compile(r"suicid|kill myself|self[- ]harm|funeral|stillborn|miscarriage|depress|feels? done|aborto|automutila", re.I)   # só títulos claramente pesados; "morte/enterrar" sozinhos NÃO bloqueiam (relatos bons caíam)


def _sensivel(p):
    """Fora do ar: suicídio/automutilação/abuso sexual (primeiros 1500 caracteres) e luto/doença/morte no TÍTULO — rendem pouco e o TikTok limita."""
    return bool(_FORTE.search(p["text"][:1500]) or _FORTE.search(p["title"]) or _TITULO.search(p["title"]))


def _banco():
    import os
    f = Path(os.environ.get("ESTADO_DIR", "/tmp/estado")) / "banco.json"
    try:
        used = _used()
        return [p for p in json.loads(f.read_text()) if p["id"] not in used and not _sensivel(p)]
    except Exception:
        return []


def pick_story(n=3):
    """Até n relatos REAIS e novos, escolhidos entre os mais polêmicos/votados da semana de várias comunidades.
    Lista vazia => história original (só como último recurso). Para voltar ao modo antigo: git revert do commit 'Historias: ...'."""
    used, cands = _used(), []
    cands += _banco()          # candidatos já guardados (banco.py) — sem depender do Reddit na hora
    if len(cands) >= n:
        vistos, uniq = set(), []
        for p in sorted(cands, key=_nota, reverse=True):
            if p["id"] not in vistos:
                vistos.add(p["id"]); uniq.append(p)
        DEBUG.append(f"banco: {len(cands)} candidatos")
        return _longos_primeiro(uniq)[:n]
    for sub in random.sample(SUBS, min(5, len(SUBS))):
        for kind in ("top", "controversial"):
            try:
                cands += [p for p in fetch_posts(sub, kind) if 2500 <= len(p["text"]) <= 20000 and p["id"] not in used and not _sensivel(p)]
            except Exception as e:
                DEBUG.append(f"reddit r/{sub}/{kind}: erro {type(e).__name__} {str(e)[:80]}")
            time.sleep(PAUSA_S)
    vistos, uniq = set(), []
    for p in sorted(cands, key=_nota, reverse=True):
        if p["id"] not in vistos:
            vistos.add(p["id"]); uniq.append(p)
    return _longos_primeiro(uniq)[:n]


PPM = lang.L["ppm"]   # palavras narradas por minuto com a voz em +8% (medido em 31/10: ~198 wpm; antes eu supunha 240)


# 09/11: o dono nao quis mais 5:00 fixo (so ~15% do video e visto). Cada historia sorteia uma duracao das opcoes da PROPRIA comunidade (lang.py: alvo_opcoes)
# para comparar por comunidade qual segura mais; > 60 s mantem a elegibilidade ao Creator Rewards. ALVO_MIN=2 no ambiente forca um valor.
def _cerebro():
    for d in (os.environ.get("CEREBRO_DIR"), os.environ.get("ESTADO_DIR", "/tmp/estado")):   # pesos vem da branch `analises`; estado = legado
        try:
            if d: return json.loads((Path(d) / "cerebro.json").read_text())
        except Exception:
            pass
    return {}


def _sortear_duracao():
    """Sorteia a duracao pelos pesos aprendidos (cerebro.py); sem aprendizado ainda => uniforme entre lang.alvo_opcoes."""
    w = {float(k): v for k, v in (_cerebro().get("pesos_duracao") or {}).items() if DUR_OK[0] <= float(k) <= DUR_OK[1]}
    if not w:
        return random.choice(lang.L.get("alvo_opcoes") or [5])
    return random.choices(list(w), weights=list(w.values()), k=1)[0]


DUR_OK = (1.1, 4.0)
ALVO_MIN = float(os.environ.get("ALVO_MIN") or _sortear_duracao())
ALVO_LBL = f"{int(ALVO_MIN)}:{int(round(ALVO_MIN % 1 * 60)):02d}"


def plano(post=None):
    """Cada vídeo tem ~5 min (~1200 palavras). O nº de partes depende do tamanho do relato real."""
    pal = int(ALVO_MIN * PPM)
    if post:
        w = len(post["text"].split())
        n = max(1, min(5, (w + 500) // pal))
    else:
        n = random.randint(1, 3)
    return {"alvo_min": ALVO_MIN, "n": n, "pal": pal}


def _divisao(pl):
    n, pal = pl["n"], pl["pal"]
    if lang.CODE != "pt":
        corpo = (f"Each part is a {ALVO_LBL}-minute narrated video: write about {pal} words per part (between {int(pal*0.92)} and {int(pal*1.08)}), pure story, no filler or repetition: "
                 "use every detail, line of dialogue, thought and context of the source text (without inventing important events) so the text reaches the requested length.")
        if n == 1:
            return "The story becomes ONE SINGLE video (1 part), with no continuation hooks: open with the strong hook and close with the resolution and a question that invites comments. " + corpo
        return (f"Split it into EXACTLY {n} PARTS. " + corpo +
                " OPENING RULE: every part (including 2, 3, 4...) starts with ONE self-explanatory hook sentence that names who is who and the conflict in a few words, for viewers who did not see the previous part; never open with 'In the end', 'So', 'After that' or any reference to what came before. Vary the first sentence: never reuse one from another part.")
    corpo = (f"Cada parte é um vídeo de {ALVO_LBL} minutos narrados: escreva cerca de {pal} palavras por parte (entre {int(pal*0.92)} e {int(pal*1.08)}), "
             "pura história, sem enrolação nem repetição: aproveite todos os detalhes, falas, pensamentos e contexto do texto-base "
             "(sem inventar acontecimentos importantes) para o texto ter o tamanho pedido.")
    if n == 1:
        return ("A história vira UM ÚNICO vídeo (1 parte), sem ganchos de continuação: abre com o gancho forte e fecha com o desfecho "
                "e uma pergunta que gere comentários. " + corpo)
    return (f"Divida em EXATAMENTE {n} PARTES. " + corpo +
            " REGRA DE ABERTURA: toda parte (inclusive 2, 3, 4...) começa com UMA frase de gancho que se explica sozinha, "
            "dizendo quem é quem e o conflito em poucas palavras, para quem caiu nela sem ver a parte anterior; nunca abra com 'No fim', 'Então', 'Depois disso' nem referência ao que veio antes. "
            "Varie a primeira frase: nunca repita a mesma de outra parte.")


def _validate(d, pl):
    ps = d.get("partes", [])
    if len(ps) != pl["n"]: raise ValueError(f"{len(ps)} partes (precisa de {pl['n']})")
    for i, p in enumerate(ps, 1):
        n = len(p["texto"].split())
        if not pl["pal"] * 0.75 <= n <= pl["pal"] * 1.5: raise ValueError(f"parte {i} com {n} palavras (alvo {pl['pal']})")
    if len(d.get("fundos", [])) < 2: raise ValueError("poucos fundos")
    d["_plano"] = pl
    return d


def write(post=None):
    """post=None => história original. Levanta writer.TopicRejected se o filtro recusar."""
    pl = plano(post)
    print(f"plano: {pl['n']} parte(s) de ~{pl['pal']} palavras (alvo {pl['alvo_min']} min)", flush=True)
    user = (f"{'Texto-base' if lang.CODE == 'pt' else 'Source text'} (r/{post['sub']}): {post['title']}\n\n{post['text'][:20000]}" if post
            else ("Sem texto-base: crie uma história ORIGINAL no estilo AITA/histórias do Reddit." if lang.CODE == "pt"
            else "No source text: create an ORIGINAL story in the AITA / Reddit stories style."))
    system = (SYSTEM if lang.CODE == "pt" else SYSTEM_I18N.replace("@@IDIOMA@@", lang.L["idioma"]).replace("@@NOMES@@", lang.L["nomes"])).replace("@@DIVISAO@@", _divisao(pl))
    tokens = int(min(30000, max(8192, pl["n"] * pl["pal"] * 3.5)))
    errs = []
    melhor = None
    user0, fb = user, ""
    for name, url, key, model in writer.providers():
        for attempt in range(4):
            try:
                d = writer._chat(url, key, model, system, user0 + fb, tokens=tokens)
                if d.get("rejeitar"): raise writer.TopicRejected("rejeitada")
                try:
                    return _validate(d, pl)
                except ValueError:
                    ps = d.get("partes", [])
                    if len(ps) == pl["n"] and len(d.get("fundos", [])) >= 2 and all(0.6 * pl["pal"] <= len(p["texto"].split()) <= 1.8 * pl["pal"] for p in ps):
                        dev = max(abs(len(p["texto"].split()) / pl["pal"] - 1) for p in ps)
                        if melhor is None or dev < melhor[0]: melhor = (dev, d)   # guarda o mais proximo do alvo, usado se nenhuma tentativa passar no limite estreito
                    raise
            except writer.TopicRejected:
                raise
            except Exception as e:
                errs.append(f"{name}: {type(e).__name__} {str(e)[:100]}")
                if isinstance(e, ValueError) and ("palavras" in str(e) or "partes" in str(e)):   # devolve o erro ao modelo para ele corrigir o tamanho
                    fb = f"\n\nPREVIOUS ATTEMPT REJECTED: {e}. Fix exactly this: respect the number of parts and write FULL-length parts (every part about {pl['pal']} words; count them); do not shorten."
                writer.time.sleep(6 * (attempt + 1))
                if any(c in str(e) for c in ("401", "402", "403", "404", "410")): break
    if melhor:
        print(f"aviso: usando a tentativa mais proxima do alvo (desvio {melhor[0]:.0%})", flush=True)
        melhor[1]["_plano"] = pl
        return melhor[1]
    resumo = {}
    for x in errs: resumo.setdefault(x.split(":")[0], x[:110])
    raise RuntimeError("LLM falhou -> " + " | ".join(resumo.values()))
