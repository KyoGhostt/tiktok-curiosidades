"""Cadeia de IAs (gratis) para a serie 2D: tenta cada provedor do writer.providers() e troca de modelo sozinho se um for aposentado.
A NVIDIA fica FORA daqui de proposito: ela e do CEO (e o dono quer gastar pouco dela)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import writer


def provedores():
    ps = [p for p in writer.providers() if p[0] != "nvidia"]
    ordem = {"gemini": 0, "gemini2": 1, "groq": 2, "openrouter": 3, "gemini-lite": 4, "freellm": 5}
    return sorted(ps, key=lambda p: ordem.get(p[0], 9))


def pergunta(system, user, tokens=8000, tentativas=2, validar=None):
    """Retorna (dict, nome_do_provedor). `validar(dict)` pode levantar erro para pedir nova tentativa."""
    ultimo = "nenhum provedor configurado"
    for nome, url, key, model in provedores():
        if nome == "groq" and len(system) + len(user) > 9000:   # Groq gratis recusa prompt grande (413)
            continue
        for t in range(tentativas):
            try:
                d = writer._chat(url, key, model, system, user, tokens=tokens)
                if validar: validar(d)
                return d, nome
            except Exception as e:
                ultimo = f"{nome}: {str(e)[:120]}"
                print(f"  [{nome}] tentativa {t + 1} falhou: {str(e)[:120]}", flush=True)
    raise RuntimeError("todas as IAs falharam (" + ultimo + ")")
