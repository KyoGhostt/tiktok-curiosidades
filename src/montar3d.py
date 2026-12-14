"""Monta o roteiro 3D a partir de MODELOS prontos (roteiros/modelos.json). A IA so escolhe a ordem e escreve as falas; a geometria e fixa e ja testada."""
import json, copy
from pathlib import Path

MODELOS = json.loads((Path(__file__).parent.parent / "roteiros" / "modelos.json").read_text())
PRE = {"caixa_dagua": "telhado", "esgoto": "telhado", "poste_energia": "telhado", "disjuntor": "telhado", "solar_painel": "telhado", "solar_sem_inversor": "telhado",
       "solar_inversor": "telhado", "solar_bateria": "telhado", "gerador_apoio": "telhado", "bomba_filtro": "piscina_cheia", "chuveirao": "piscina_cheia"}
CICLO = [["alto", "frontal", "lado"], ["frontal", "alto", "detalhe"], ["lado", "frontal", "alto"]]


def catalogo():
    return "\n".join(f"- {k}: {v['desc']}" for k, v in MODELOS.items())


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
             "zooms": [1.65, 1.4, 1.55] if i % 2 == 0 else [1.45, 1.6, 1.4], "bpos": mo.get("bpos") or [2.1 * lado, 1.6], "bsc": 0.95}
        zm = mo.get("zoom_mult", 1.0); b["zooms"] = [round(z * zm, 2) for z in b["zooms"]]
        if mo.get("rebobina") and e.get("rebobina", True) and i > 0: b["rebobina"] = True
        beats.append(b); feitos.add(mid)
    if len(beats) < 8: raise ValueError("plano com poucos modelos validos: " + "; ".join(aviso))
    if len(aviso) > 3: raise ValueError("muitos erros no plano: " + "; ".join(aviso))
    return {"titulo": plano.get("titulo", "Você comprou. E agora?"), "legenda": plano.get("legenda"), "voz": voz, "base": "campo", "beats": beats}


if __name__ == "__main__":   # teste: python montar3d.py plano.json saida.json
    import sys
    p = json.loads(Path(sys.argv[1]).read_text()); Path(sys.argv[2]).write_text(json.dumps(montar(p), ensure_ascii=False, indent=1))
