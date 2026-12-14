"""QA visual do roteiro 3D: para cada beat, um still do fim do beat vai pra um modelo com visao (Gemini) que diz se a fala/selos aparecem na imagem.
Uso: qa3d.py roteiro.json plan.json stills_dir saida_qa.json [feedback.txt]   Sai com codigo 0 sempre; ok=true/false no JSON."""
import json, sys, os, base64, re
from pathlib import Path
import requests

URL = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
CHAVES = [k for k in (os.environ.get("GEMINI_API_KEY"), os.environ.get("GEMINI_API_KEY_2")) if k]
MODELOS = ["gemini-2.5-flash", "gemini-2.5-flash-lite"]


def perguntar(img, frase, selos, props, mostra=None):
    txt = (f"Quadro de um vídeo 3D de TikTok (mascote Zeca de capacete laranja num diorama). Narração neste momento (contexto, pode ser abstrata): \"{frase}\". O quadro DEVE mostrar: {mostra or frase}. "
           f"Selos na tela: {selos}. Peças da cena: {props}.\n"
           "Responda SÓ JSON {\"ok\":true|false,\"problema\":\"...\"}. ok=true somente se: (1) a ação/ideia da narração aparece de forma clara e reconhecível na imagem; "
           "(2) os objetos principais estão inteiros, visíveis e não tapados ou cortados (o mascote PODE estar fora do quadro ou pequeno: isso NÃO é problema; só é problema se ele tapar o objeto principal ou se houver objetos atravessando um ao outro ou flutuando); (3) cada selo tem a ver com o que se vê. "
           "Convenções aceitas: canos grossos podem representar fios/tubulações, canos rente ao chão representam tubulação enterrada, tudo é low-poly. Seja tolerante com estilo low-poly e com detalhes pequenos. Só ok=false para problema GRAVE: a ação/objeto principal não aparece, objeto principal cortado/tapado, ou objetos claramente atravessando um ao outro. Em ok=false diga em 1 frase curta, em português, o que corrigir.")
    b64 = base64.b64encode(Path(img).read_bytes()).decode()
    corpo = {"temperature": 0, "max_tokens": 300, "reasoning_effort": "none", "response_format": {"type": "json_object"},
             "messages": [{"role": "user", "content": [{"type": "text", "text": txt}, {"type": "image_url", "image_url": {"url": "data:image/png;base64," + b64}}]}]}
    for chave in CHAVES:
        for m in MODELOS:
            try:
                corpo["model"] = m
                r = requests.post(URL, headers={"Authorization": f"Bearer {chave}"}, json=corpo, timeout=90)
                if r.status_code != 200: continue
                t = r.json()["choices"][0]["message"]["content"]
                return json.loads(re.search(r"\{.*\}", t, re.S).group(0))
            except Exception:
                continue
    return None


def main(rot, plan, stills, out, fb=None):
    R = json.load(open(rot)); P = json.load(open(plan))["beats"]; falhas = []; aval = 0
    for i, b in enumerate(R["beats"]):
        t0, t1 = P[i][0], P[i][1]; res = None
        for fr in (int((t0 + (t1 - t0) * 0.4) * 24) + 1, int((t0 + (t1 - t0) * 0.85) * 24) + 1):   # 2 quadros por beat: basta 1 mostrar a acao
            img = Path(stills) / f"f_{fr:04d}.png"
            if not img.exists(): continue
            r1 = perguntar(img, b["frase"], [s[0] for s in b.get("selos", [])], sorted({p["tipo"] for p in b.get("props", [])}), b.get("mostra"))
            if r1 is None: continue
            res = r1
            if r1.get("ok"): break
        if res is None: continue   # sem resposta do modelo: nao conta contra nem a favor
        aval += 1
        if not res.get("ok"): falhas.append({"beat": i, "problema": str(res.get("problema", ""))[:200]})
        print(i, res, flush=True)
    n = len(R["beats"]); ok = aval >= n * 0.6 and len(falhas) <= max(3, n // 4)
    Path(out).write_text(json.dumps({"ok": ok, "avaliados": aval, "falhas": falhas}, ensure_ascii=False, indent=1))
    if fb: Path(fb).write_text("\n".join(f"- beat {f['beat'] + 1}: {f['problema']}" for f in falhas))
    print("QA", "OK" if ok else "REPROVADO", aval, "avaliados", len(falhas), "falhas")


if __name__ == "__main__": main(*sys.argv[1:6])
