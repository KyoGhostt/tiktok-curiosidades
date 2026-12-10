"""Gera roteiro 3D (JSON) por IA. Uso: roteiro3d.py "<tema>" saida.json [explicativo]"""
import json, sys, os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import writer

PROPS = "casa(cor: cream/teal/pink/blue), predio, arvore, pinheiro, moita, caixa_dagua, cano(a,b=[x,y,z]), seta(a,b,cor red/green), caminhao, fabrica, vaca, muro, poste, estaca(a=altura), rio, estrada, lixo, terra(a,b tamanho), lote(a,b), escada, carro, flor, banco, cerca, hidrante, bloco(a=[largura,prof,altura], cor), cilindro(a=raio,b=altura,cor), esfera(a=raio,cor), ponte, torre_eletrica, painel_solar, barragem, subestacao, bueiro, tijolo, barril, vela, porao (sala em corte, frente aberta: personagens entram com \"bz\":0.1 e \"bpos\":[x,y] iguais ao pos do porao; câmera \"frontal\" ou \"detalhe\"; só use para cenas dentro de porão/sala), canoL (cano em L ligando de:\"id\" para:\"id\" — dê \"id\" a casas, caixas e fábricas)"
CAMS = ["alto", "topo", "frontal", "detalhe", "heroi", "lado", "longe", "zoomout"]
EMOS = ["neutro", "feliz", "surpreso", "bravo", "triste", "pensando"]
GESTOS = ["nenhum", "acenar", "apontar", "choque", "pular", "cintura", "pensar"]
ANIMS = ["surgir", "crescer", "tremer", "afundar", "pulsar"]
TIPOS = {"casa", "predio", "arvore", "pinheiro", "moita", "caixa_dagua", "cano", "seta", "caminhao", "fabrica", "vaca", "muro", "poste", "estaca", "rio", "estrada", "lixo", "terra", "lote", "escada", "carro", "flor", "banco", "cerca", "hidrante", "bloco", "cilindro", "esfera", "ponte", "torre_eletrica", "painel_solar", "barragem", "subestacao", "bueiro", "tijolo", "barril", "vela", "porao", "canoL"}
SYSTEM = f"""Você escreve roteiros de vídeos curtos (30 a 50 s) de TikTok no Brasil, no estilo "Sr Bigú te explica": um mascote 3D, o Zeca (operário de capacete laranja), explica como as coisas funcionam num diorama 3D em português do Brasil.
Responda SÓ JSON: {{"titulo": "...", "legenda": "texto curto do post com 3 hashtags", "beats": [ ... ]}}.
Cada beat = uma frase falada (8 a 16 palavras, simples, curiosa) + cena. Campos do beat:
"frase", "rotulo" (opcional, 1 a 3 palavras em MAIÚSCULAS que aparece na tela), "cam" ({CAMS}), "foco" [x,y] (ponto que a câmera olha; o mundo vai de x -6..6 e y 0..9, o rio fica em y=8.5), "boneco" (true/false, default true), "emo" ({EMOS}), "gesto" ({GESTOS}),
"props": lista de {{"tipo","pos":[x,y],"cor","esc","rot","a","b","anim"({ANIMS}), "dura" (opcional: nº de beats até sumir; use 1 em setas)}}. Tipos: {PROPS}.
Regras: 8 a 12 beats. Beat 1 = gancho forte (pergunta ou fato chocante). Último beat = fechamento curto convidando a seguir a conta. Props aparecem no beat em que são citados e FICAM nos beats seguintes (não repita). Posicione props perto do foco (até 3 unidades). Cano/seta usam a e b com 3 números [x,y,z] (z do cano = 0.2). Use rótulos nos termos técnicos. Varie câmeras e emoções. Fatos corretos, nada perigoso. Cores válidas: red orange yellow green blue teal pink cream brown white black concrete metal brick sand water lilac. Temas: engenharia, construção, cidade, casa, água, energia, transporte. Para coisas sem prop pronto, MONTE com bloco/cilindro/esfera coloridos e use rótulos para nomear cada parte (ex.: cabine = bloco azul rotulado CABINE); nunca use um prop com outro significado (caixa_dagua só para caixa d'água)."""


def gerar(tema):
    erros = []
    for nome, url, key, model in writer.providers():
        try:
            d = writer._chat(url, key, model, SYSTEM, f"Tema: {tema}", tokens=6000)
            B = d["beats"]; assert 6 <= len(B) <= 16
            for b in B:
                assert b.get("frase") and len(b["frase"].split()) >= 4
                b["cam"] = b.get("cam") if b.get("cam") in CAMS else "alto"
                b["emo"] = b.get("emo") if b.get("emo") in EMOS else "neutro"
                b["gesto"] = b.get("gesto") if b.get("gesto") in GESTOS else "nenhum"
                b["foco"] = (b.get("foco") or [0, 3])[:2]
                b["props"] = [p for p in b.get("props", []) if p.get("tipo") in TIPOS]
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
