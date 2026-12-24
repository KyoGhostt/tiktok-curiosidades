"""Testa cada LLM configurado. Mostra so nome e ok/erro (nunca a chave)."""
import sys, requests
sys.path.insert(0, "src")
import writer
ps = writer.providers()
print("provedores configurados:", [p[0] for p in ps])
for name, url, key, model in ps:
    if name == "nvidia": print("nvidia      PULADO (dono pediu pra nao gastar)"); continue
    try:
        r = requests.post(url, headers={"Authorization": f"Bearer {key}"}, timeout=60,
                          json={"model": model, "max_tokens": 20, "messages": [{"role": "user", "content": "Responda so: ok"}]})
        txt = ""
        if r.ok: txt = r.json()["choices"][0]["message"]["content"][:20].replace("\n", " ")
        print(f"{name:11} {model[:35]:35} HTTP {r.status_code} {'OK ' + txt if r.ok else r.text[:90].replace(chr(10), ' ')}")
    except Exception as e:
        print(f"{name:11} ERRO {str(e)[:90]}")
