"""Monta o roteiro 3D a partir de MODELOS prontos (roteiros/modelos.json). A IA so escolhe a ordem e escreve as falas; a geometria e fixa e ja testada."""
import json, copy
from pathlib import Path

MODELOS = json.loads((Path(__file__).parent.parent / "roteiros" / "modelos.json").read_text())
PRE = {"caixa_dagua": "telhado", "esgoto": "telhado", "poste_energia": "telhado", "disjuntor": "telhado", "solar_painel": "telhado", "solar_sem_inversor": "telhado",
       "solar_inversor": "telhado", "solar_bateria": "telhado", "gerador_apoio": "telhado", "bomba_filtro": "piscina_cheia", "chuveirao": "piscina_cheia", "piscina_luz": "piscina_cheia", "piscina_quadro": "piscina_cheia", "piscina_cerca": "piscina_cheia"}
CICLO = [["alto", "frontal", "lado"], ["frontal", "alto", "detalhe"], ["lado", "frontal", "alto"]]


SERIES = {
    "fazenda": ["faz_campo", "faz_celeiro", "faz_porcos", "faz_ovelhas", "faz_cavalo", "faz_cachorro", "faz_feno", "faz_bebedouro", "faz_lhama", "faz_arvores", "faz_problema", "faz_final"],
    "piscina": ["lote_vazio", "escavar", "piscina_concreto", "erro_piscina_sem_agua_tratada", "piscina_cheia", "bomba_filtro", "piscina_quadro", "chuveirao", "piscina_cerca", "piscina_luz", "acabamento", "final_confete"],
    "solar": ["lote_vazio", "paredes_tijolo", "telhado", "solar_painel", "solar_sem_inversor", "solar_inversor", "solar_bateria", "gerador_apoio", "disjuntor", "acabamento", "final_confete"],
    "casa": ["lote_vazio", "erro_sem_fundacao", "fundacao_estacas", "pilares_vigas", "paredes_tijolo", "chuva_agua_entra", "telhado", "caixa_dagua", "esgoto", "poste_energia", "disjuntor", "acabamento", "final_confete"],
}


def serie_do_tema(tema):
    t = (tema or "").lower()
    if any(k in t for k in ("fazenda", "bicho", "animal", "vaca", "cavalo", "porco", "ovelha")): return "fazenda"
    if "piscina" in t: return "piscina"
    if "solar" in t or "energia" in t: return "solar"
    return "casa"


def catalogo(tema=None):
    ids = SERIES[serie_do_tema(tema)] if tema else list(MODELOS)
    return "\n".join(f"- {k}: {MODELOS[k]['desc']}" for k in ids if k in MODELOS)


CAND = [(1.5, 2.0), (-1.5, 2.0)]


def _pts(p):
    out = []
    if p.get("pos"): out.append((p["pos"][0], p["pos"][1]))
    for k in ("a", "b"):
        v = p.get(k)
        if isinstance(v, list) and len(v) >= 2: out.append((v[0], v[1]))
    return out


def _livre(ativos):
    """escolhe o canto onde o Zeca nao encosta em nenhuma peca ativa (distancia >= 1.5)"""
    pts = [q for p in ativos if p["tipo"] not in ("confete", "chuva", "lote", "cerca", "casa", "bloco", "buraco", "piscina") for q in _pts(p)]
    return max(CAND, key=lambda c: min([((c[0] - x) ** 2 + (c[1] - y) ** 2) ** 0.5 for x, y in pts] or [9]))


def montar(plano, voz="pt-BR-AntonioNeural"):
    """plano: {titulo, legenda, beats:[{modelo, frase, selos?, rebobina?}]} -> roteiro (dict) pro aula3d. Levanta ValueError se o plano nao presta."""
    feitos, beats, aviso = set(), [], []
    for k, e in enumerate(plano["beats"]):
        mid = e.get("modelo"); mo = MODELOS.get(mid)
        if not mo: aviso.append(f"modelo desconhecido: {mid}"); continue
        if PRE.get(mid) and PRE[mid] not in feitos: aviso.append(f"{mid} sem {PRE[mid]} antes"); continue
        i = len(beats); props = copy.deepcopy(mo["props"])
        for p in props:
            rel = p.pop("some_em_rel", None)
            if rel is not None: p["some_em"] = i + rel
        xs = [p["pos"][0] for p in props if p.get("pos")] or [0]
        lado = 1 if sum(xs) / len(xs) < 0 else -1
        selos = [s for s in (e.get("selos") or []) if isinstance(s, (list, tuple)) and len(s) == 2][:3] or mo["selos"]
        b = {"frase": e["frase"], "mostra": mo["desc"], "props": props, "selos": [[str(s[0])[:22].upper(), s[1] if s[1] in ("mau", "bom", "peca") else "peca"] for s in selos],
             "emo": mo["emo"], "gesto": mo["gesto"], "foco": [0, 4.0], "foco_fixo": True, "zoom": 1.25, "cams": CICLO[i % 3],
             "zooms": [1.65, 1.4, 1.55] if i % 2 == 0 else [1.45, 1.6, 1.4], "bpos": None, "bsc": 0.7}
        zm = mo.get("zoom_mult", 1.0); b["zooms"] = [round(z * zm, 2) for z in b["zooms"]]
        if mo.get("rebobina") and e.get("rebobina", True) and i > 0: b["rebobina"] = True
        ativos = [p for bb in beats for p in bb["props"] if p.get("some_em", 999) > i] + props
        b["bpos"] = list(_livre(ativos)); beats.append(b); feitos.add(mid)
    if len(beats) < 11: raise ValueError("plano com poucos modelos validos: " + "; ".join(aviso))
    if len(aviso) > 3: raise ValueError("muitos erros no plano: " + "; ".join(aviso))
    return {"titulo": plano.get("titulo", "Você comprou. E agora?"), "legenda": plano.get("legenda"), "voz": voz, "base": "campo", "beats": beats}


if __name__ == "__main__":   # teste: python montar3d.py plano.json saida.json
    import sys
    p = json.loads(Path(sys.argv[1]).read_text()); Path(sys.argv[2]).write_text(json.dumps(montar(p), ensure_ascii=False, indent=1))
