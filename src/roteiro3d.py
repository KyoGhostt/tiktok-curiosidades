"""Gera roteiro 3D (JSON) por IA. Uso: roteiro3d.py "<tema>" saida.json [explicativo]"""
import json, sys, os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import writer

PROPS = "casa(cor: cream/teal/pink/blue), predio, arvore, pinheiro, moita, caixa_dagua, cano(a,b=[x,y,z]), seta(a,b,cor red/green), caminhao, fabrica, vaca, muro, poste, estaca(a=altura), rio, estrada, lixo, terra(a,b tamanho), lote(a,b), escada, carro, flor, banco, cerca, hidrante, bloco(a=[largura,prof,altura], cor), cilindro(a=raio,b=altura,cor), esfera(a=raio,cor), ponte, torre_eletrica, painel_solar, barragem, subestacao, bueiro, tijolo, barril, vela, porao (sala em corte, frente aberta: personagens entram com \"bz\":0.1 e \"bpos\":[x,y] iguais ao pos do porao; câmera \"frontal\" ou \"detalhe\"; só use para cenas dentro de porão/sala), canoL (cano em L ligando de:\"id\" para:\"id\" — dê \"id\" a casas, caixas e fábricas)"
CAMS = ["alto", "topo", "frontal", "detalhe", "heroi", "lado", "longe", "zoomout"]
EMOS = ["neutro", "feliz", "surpreso", "bravo", "triste", "pensando"]
GESTOS = ["nenhum", "acenar", "apontar", "choque", "pular", "cintura", "pensar", "martelar"]
ANIMS = ["surgir", "crescer", "tremer", "afundar", "pulsar", "subir", "cair"]
TIPOS = {"casa", "predio", "arvore", "pinheiro", "moita", "caixa_dagua", "cano", "seta", "caminhao", "fabrica", "vaca", "muro", "poste", "estaca", "rio", "estrada", "lixo", "terra", "lote", "escada", "carro", "flor", "banco", "cerca", "hidrante", "bloco", "cilindro", "esfera", "ponte", "torre_eletrica", "painel_solar", "barragem", "subestacao", "bueiro", "tijolo", "barril", "vela", "porao", "canoL"}
EXEMPLO = json.dumps(json.loads((Path(__file__).parent.parent / "roteiros" / "terreno.json").read_text())["beats"][:4], ensure_ascii=False)
SYSTEM = f"""Você escreve roteiros de vídeos de 90 a 130 s de TikTok no Brasil: um mascote 3D, o Zeca (operário de capacete laranja), explica como as coisas funcionam num diorama 3D. Formato dos canais campeões: "Você comprou/construiu X. E agora?": ERRO (a versão ingênua falha, selo vermelho) -> REBOBINA -> PEÇA CERTA (selo verde + selo amarelo com o nome da peça), um problema por beat, com números reais curtos quando houver.
Responda SÓ JSON: {{"titulo": "...", "legenda": "texto curto do post com 3 hashtags", "beats": [ ... ]}}.
Beat: {{"frase" (14 a 24 palavras, falada), "cam": "alto", "foco": [x,y], "foco_fixo": true, "zoom": 1.8, "emo" ({EMOS}), "gesto" ({GESTOS}), "props": [...], "selos": [["TEXTO CURTO","mau|bom|peca"], ...] (até 3; mau=vermelho problema, bom=verde solução, peca=amarelo nome da peça nova), "rebobina": true (no beat que corrige o erro do beat anterior)}}.
Props: {{"tipo","pos":[x,y] ou [x,y,z],"cor","esc","a","b","anim"({ANIMS}),"id","dura"}}. Tipos: {PROPS}, mais "confete" (festa, só no último beat) e "chuva" (problema de chuva). Cano: a,b=[x,y,z]. canoL liga dois props com ids: {{"tipo":"canoL","de":"id1","para":"id2","cor":"blue"}}.
Regras: 12 a 14 beats. Beat 1 = gancho ("Você comprou ... E agora?"). Último beat = confete + "se já sabia comenta X, se aprendeu comenta Y". O mundo vai de x -4..4 e y 1..8 (a ação fica em volta de [0,4]); foco_fixo sempre true e foco [0,4] salvo exceção. Props aparecem no beat em que são citados e FICAM depois (não repita); use "some_em": índice do beat onde sai uma peça provisória. Mantenha props perto do foco (até 3 unidades). Não invente tipos. Exemplo dos 4 primeiros beats de outro tema (copie o estilo, não o conteúdo): {EXEMPLO}"""


REGRA_VISUAL = """
REGRA DE OURO: toda frase e todo selo tem que MOSTRAR a ação na tela naquele beat. Se a fala diz 'afunda', use anim "afundar" (afunda 1.8); 'sobem' paredes/pilares: anim "subir" com blocos (bloco a=[largura,profundidade,altura]); algo cai/entra no chão: anim "cair"; água subindo: bloco cor "water" anim "subir". Mostre o ERRO acontecendo (não só o texto), depois rebobina e mostre a SOLUÇÃO. Peças pequenas e poucas por beat (máx. 5). Nunca invente selo que não tem objeto correspondente na imagem. Gesto "martelar" quando o Zeca constrói. Tudo acontece em volta de [0,4], dentro de um lote de 3x3.
"""
SYSTEM = SYSTEM + REGRA_VISUAL


def _fb():
    f = os.environ.get("QA_FEEDBACK")
    if f and Path(f).exists(): return "\n\nA versão anterior FALHOU na checagem visual. Corrija estes problemas:\n" + Path(f).read_text()[:1500]
    return ""


SYSTEM_PLANO = """Você escreve roteiros de TikTok BR de 90 a 130 s no formato "Você comprou X. E agora?": o mascote Zeca explica passo a passo num diorama 3D. Você NÃO inventa objetos: só ESCOLHE, em ordem, modelos prontos do catálogo e escreve a fala de cada um.
CATÁLOGO:
{cat}
Responda SÓ JSON: {{"titulo": "...", "legenda": "texto curto com 3 hashtags", "beats": [{{"modelo": "id_do_catalogo", "frase": "14 a 24 palavras faladas, com número real quando houver", "selos": [["TEXTO CURTO","mau|bom|peca"]] (opcional, até 3)}}]}}
Regras: 12 a 14 beats (OBRIGATÓRIO no mínimo 12; vídeo final de 90 a 130 s, então cada frase com 20 a 28 palavras). Primeiro beat = gancho. Último = "final_confete" com frase pedindo "se já sabia comenta X, se aprendeu comenta Y". Estrutura erro -> solução: use modelos "erro_*" ou com selo vermelho antes da solução. Respeite os "(precisa de ...)": o modelo exigido tem que vir ANTES. A frase tem que combinar com o que o modelo mostra. Use SÓ os modelos do catálogo acima (já filtrado pelo tema). Se faltar modelo para chegar a 12 beats, pode repetir um modelo até 2 vezes com frase diferente (nunca dois seguidos). Se nenhum catálogo combina com o tema, responda {{"beats": []}}.
"""


def gerar_plano(tema):
    import montar3d
    erros = []
    for nome, url, key, model in writer.providers():
        try:
            d = writer._chat(url, key, model, SYSTEM_PLANO.format(cat=montar3d.catalogo(tema)), f"Tema: {tema}" + _fb(), tokens=6000)
            if not d.get("beats"): raise ValueError("tema fora do catalogo")
            for b in d["beats"]: assert b.get("frase") and len(b["frase"].split()) >= 4
            return montar3d.montar(d)
        except Exception as e:
            erros.append(f"{nome}: {e}")
    raise RuntimeError("plano falhou: " + " | ".join(erros))


def gerar(tema):
    try: return gerar_plano(tema)
    except Exception as e: print("modo modelos nao serviu:", str(e)[:200], "-> modo livre")
    return gerar_livre(tema)


def gerar_livre(tema):
    erros = []
    for nome, url, key, model in writer.providers():
        try:
            d = writer._chat(url, key, model, SYSTEM, f"Tema: {tema}" + _fb(), tokens=9000)
            B = d["beats"]; assert 8 <= len(B) <= 18
            for b in B:
                assert b.get("frase") and len(b["frase"].split()) >= 4
                b["cam"] = b.get("cam") if b.get("cam") in CAMS else "alto"
                b["emo"] = b.get("emo") if b.get("emo") in EMOS else "neutro"
                b["gesto"] = b.get("gesto") if b.get("gesto") in GESTOS else "nenhum"
                b["foco"] = [0, 4.0]; b["foco_fixo"] = True; b["zoom"] = 1.25; b.pop("cam", None)
                k = B.index(b); b["cams"] = [c for c in (b.get("cams") or []) if c in CAMS][:3] or [["alto", "frontal", "lado"], ["frontal", "alto", "detalhe"], ["lado", "frontal", "alto"]][k % 3]
                b["zooms"] = [1.5, 1.15, 1.3][:len(b["cams"])] if k % 2 == 0 else [1.2, 1.4, 1.1][:len(b["cams"])]
                if b.get("boneco", True) is not False: b["bpos"] = [-2.1, 1.6] if k % 2 == 0 else [2.1, 1.6]; b["bsc"] = 0.95
                b["selos"] = [[str(x[0])[:22].upper(), x[1] if x[1] in ("mau", "bom", "peca") else "peca"] for x in b.get("selos", []) if isinstance(x, (list, tuple)) and len(x) == 2][:3]
                b["props"] = [p for p in b.get("props", []) if p.get("tipo") in TIPOS | {"confete", "chuva"}]
                for p in b["props"]:
                    p.setdefault("pos", [b["foco"][0], b["foco"][1]])
                    if p.get("anim") not in ANIMS: p["anim"] = "surgir"
                    if p["tipo"] in ("cano", "seta") and not (p.get("a") and p.get("b")): p["tipo"] = "moita"
                    if p["tipo"] == "canoL" and not (p.get("de") and p.get("para") or (p.get("a") and p.get("b"))): p["tipo"] = "moita"
            d.setdefault("voz", "pt-BR-AntonioNeural"); d.setdefault("base", "campo")
            return d
        except Exception as e:
            erros.append(f"{nome}: {e}")
    raise RuntimeError("roteiro falhou: " + " | ".join(erros))


if __name__ == "__main__":
    d = gerar(sys.argv[1]); Path(sys.argv[2]).write_text(json.dumps(d, ensure_ascii=False, indent=1)); print(d["titulo"], len(d["beats"]), "beats")
